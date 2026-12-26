"""Run the monthly equity forecast benchmark experiment."""

import warnings
from itertools import product
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf
from statsmodels.tsa.stattools import adfuller, acf
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.stats.diagnostic import acorr_ljungbox
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Input, LSTM, Dense
from tensorflow.keras.callbacks import EarlyStopping


def display(value):
    """Print tabular results in a terminal."""
    print(value)


if __name__ == "__main__":

    # Prepare the monthly series and diagnose stationarity

    pg_raw = yf.download(
        "PG",
        start="1985-01-01",
        end="2026-11-01",
        interval="1mo",
        auto_adjust=False,
        actions=False,
        progress=False,
    )
    if pg_raw.empty:
        raise ValueError("No PG price data was downloaded.")
    if isinstance(pg_raw.columns, pd.MultiIndex):
        pg_monthly_close = pg_raw["Close"].squeeze()
    else:
        pg_monthly_close = pg_raw["Close"].squeeze()
    pg_monthly_close.index = pd.to_datetime(pg_monthly_close.index).tz_localize(None)
    pg_monthly_close = pg_monthly_close.dropna().sort_index()
    pg_monthly_close.index = pg_monthly_close.index.to_period("M").to_timestamp("M")
    pg_monthly_close = pg_monthly_close.groupby(level=0).last()
    current_month_start = pd.Timestamp("2026-11-01").to_period("M").to_timestamp()
    pg_monthly_close = pg_monthly_close[pg_monthly_close.index < current_month_start]
    pg_monthly_close.name = "PG Close"
    print("Number of complete monthly observations:", len(pg_monthly_close))
    print("First available month:", pg_monthly_close.index.min().date())
    print("Last complete month:", pg_monthly_close.index.max().date())
    display(pg_monthly_close.to_frame().head())
    display(pg_monthly_close.to_frame().tail())

    yearly_close = pg_monthly_close.groupby(pg_monthly_close.index.year).last()
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    axes[0].plot(
        pg_monthly_close.index, pg_monthly_close.values, color="darkblue", linewidth=1.4
    )
    axes[0].set_title("Procter & Gamble Monthly Closing Price")
    axes[0].set_xlabel("Date")
    axes[0].set_ylabel("Closing price in US dollars")
    axes[0].grid(alpha=0.3)
    axes[1].plot(
        yearly_close.index,
        yearly_close.values,
        color="darkgreen",
        marker="o",
        linewidth=1.4,
    )
    axes[1].set_title("Procter & Gamble Final Closing Price in Each Year")
    axes[1].set_xlabel("Year")
    axes[1].set_ylabel("Closing price in US dollars")
    axes[1].grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("pg_long_term_trend.png", dpi=300, bbox_inches="tight")
    plt.show()

    def perform_adf_test(series, series_name):
        clean_series = series.dropna().astype(float)
        adf_result = adfuller(clean_series, autolag="AIC")
        return {
            "Series": series_name,
            "ADF statistic": adf_result[0],
            "p-value": adf_result[1],
            "Number of lags": adf_result[2],
            "Number of observations": adf_result[3],
            "1% critical value": adf_result[4]["1%"],
            "5% critical value": adf_result[4]["5%"],
            "10% critical value": adf_result[4]["10%"],
            "Conclusion at 5%": (
                "Stationary" if adf_result[1] < 0.05 else "Nonstationary"
            ),
        }

    pg_first_difference = pg_monthly_close.diff().dropna()
    adf_original = perform_adf_test(pg_monthly_close, "Original monthly closing price")
    adf_first_difference = perform_adf_test(
        pg_first_difference, "First-differenced closing price"
    )
    adf_results = pd.DataFrame([adf_original, adf_first_difference])
    display(adf_results.round(6))
    if adf_original["p-value"] < 0.05:
        differencing_order = 0
    elif adf_first_difference["p-value"] < 0.05:
        differencing_order = 1
    else:
        differencing_order = 2
    print("Selected nonseasonal differencing order, d:", differencing_order)

    test_months = 36
    training_data = pg_monthly_close.iloc[:-test_months].copy()
    testing_data = pg_monthly_close.iloc[-test_months:].copy()
    print("Training observations:", len(training_data))
    print("Testing observations:", len(testing_data))
    print(
        "Training period:",
        training_data.index.min().date(),
        "to",
        training_data.index.max().date(),
    )
    print(
        "Testing period:",
        testing_data.index.min().date(),
        "to",
        testing_data.index.max().date(),
    )
    if training_data.index.max() >= testing_data.index.min():
        raise ValueError("The training and test periods overlap.")

    stationary_training_data = training_data.copy()
    for difference_number in range(differencing_order):
        stationary_training_data = stationary_training_data.diff().dropna()
    fig, axes = plt.subplots(3, 1, figsize=(14, 12))
    axes[0].plot(
        stationary_training_data.index, stationary_training_data.values, color="purple"
    )
    axes[0].axhline(0, color="black", linestyle="--", linewidth=1)
    axes[0].set_title("Stationary PG Training Series")
    axes[0].set_xlabel("Date")
    axes[0].set_ylabel("Differenced price")
    axes[0].grid(alpha=0.3)
    plot_acf(stationary_training_data, lags=48, ax=axes[1], color="darkblue")
    axes[1].set_title("Autocorrelation Function of the Stationary Training Series")
    plot_pacf(
        stationary_training_data, lags=48, method="ywm", ax=axes[2], color="darkgreen"
    )
    axes[2].set_title(
        "Partial Autocorrelation Function of the Stationary Training Series"
    )
    plt.tight_layout()
    plt.savefig("pg_acf_pacf.png", dpi=300, bbox_inches="tight")
    plt.show()
    acf_values = acf(stationary_training_data, nlags=36, fft=True)
    lag_12_acf = acf_values[12]
    approximate_significance_limit = 1.96 / np.sqrt(len(stationary_training_data))
    seasonal_signal = abs(lag_12_acf) > approximate_significance_limit
    print("ACF at lag 12:", f"{lag_12_acf:.4f}")
    print("Approximate significance limit:", f"{approximate_significance_limit:.4f}")
    print("Evidence of a seasonal lag-12 relationship:", seasonal_signal)

    # Select and evaluate the statistical model

    nonseasonal_orders = list(product([0, 1, 2], [differencing_order], [0, 1, 2]))
    seasonal_orders = [(0, 0, 0, 0), (1, 0, 0, 12), (0, 0, 1, 12), (1, 0, 1, 12)]
    if seasonal_signal:
        seasonal_orders.extend(
            [(0, 1, 0, 12), (1, 1, 0, 12), (0, 1, 1, 12), (1, 1, 1, 12)]
        )
    seasonal_orders = list(dict.fromkeys(seasonal_orders))
    arima_candidate_rows = []
    for order in nonseasonal_orders:
        for seasonal_order in seasonal_orders:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    candidate_model = SARIMAX(
                        training_data.astype(float),
                        order=order,
                        seasonal_order=seasonal_order,
                        trend="n",
                        enforce_stationarity=False,
                        enforce_invertibility=False,
                    )
                    candidate_result = candidate_model.fit(disp=False, maxiter=200)
                converged = candidate_result.mle_retvals.get("converged", True)
                arima_candidate_rows.append(
                    {
                        "Order": order,
                        "Seasonal order": seasonal_order,
                        "AIC": candidate_result.aic,
                        "BIC": candidate_result.bic,
                        "Converged": converged,
                    }
                )
            except Exception:
                continue
    arima_candidates = pd.DataFrame(arima_candidate_rows)
    if arima_candidates.empty:
        raise ValueError("None of the ARIMA/SARIMA candidates could be fitted.")
    converged_candidates = arima_candidates[arima_candidates["Converged"]].copy()
    if converged_candidates.empty:
        converged_candidates = arima_candidates.copy()
    converged_candidates = converged_candidates.sort_values("AIC").reset_index(
        drop=True
    )
    best_arima_order = converged_candidates.loc[0, "Order"]
    best_seasonal_order = converged_candidates.loc[0, "Seasonal order"]
    if best_seasonal_order == (0, 0, 0, 0):
        selected_time_series_model = "ARIMA"
    else:
        selected_time_series_model = "SARIMA"
    print("Selected model type:", selected_time_series_model)
    print("Selected order:", best_arima_order)
    print("Selected seasonal order:", best_seasonal_order)
    print("\nTen candidates with the lowest AIC:")
    display(converged_candidates.head(10).round({"AIC": 2, "BIC": 2}))

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        selected_training_model = SARIMAX(
            training_data.astype(float),
            order=best_arima_order,
            seasonal_order=best_seasonal_order,
            trend="n",
            enforce_stationarity=False,
            enforce_invertibility=False,
        )
        selected_training_result = selected_training_model.fit(disp=False, maxiter=200)
    model_residuals = selected_training_result.resid.dropna()
    ljung_box_results = acorr_ljungbox(model_residuals, lags=[12], return_df=True)
    print("Selected model:", selected_time_series_model)
    print("Selected order:", best_arima_order)
    print("Selected seasonal order:", best_seasonal_order)
    print("Model AIC:", f"{selected_training_result.aic:.2f}")
    print("Model BIC:", f"{selected_training_result.bic:.2f}")
    print("\nLjung-Box residual test at lag 12:")
    display(ljung_box_results.round(6))
    ljung_box_p_value = ljung_box_results.loc[12, "lb_pvalue"]
    if ljung_box_p_value > 0.05:
        print(
            "The Ljung-Box p-value is above 0.05, so there is no significant evidence of remaining autocorrelation at lag 12."
        )
    else:
        print(
            "The Ljung-Box p-value is at or below 0.05, so some autocorrelation remains in the residuals."
        )
    diagnostic_figure = selected_training_result.plot_diagnostics(
        figsize=(12, 8), lags=36
    )
    diagnostic_figure.suptitle(
        "Residual Diagnostics for the Selected PG Model", fontsize=14, y=1.02
    )
    plt.tight_layout()
    plt.savefig("arima_diagnostics.png", dpi=300, bbox_inches="tight")
    plt.show()

    price_history = training_data.astype(float).tolist()
    arima_history = pd.Series(price_history, dtype=float)
    sma1_predictions = []
    sma12_predictions = []
    arima_predictions = []
    for test_date, actual_price in testing_data.items():
        sma1_prediction = price_history[-1]
        sma12_prediction = np.mean(price_history[-12:])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rolling_arima_model = SARIMAX(
                arima_history,
                order=best_arima_order,
                seasonal_order=best_seasonal_order,
                trend="n",
                enforce_stationarity=False,
                enforce_invertibility=False,
            )
            rolling_arima_result = rolling_arima_model.fit(disp=False, maxiter=200)
        arima_prediction = float(rolling_arima_result.forecast(steps=1).iloc[0])
        sma1_predictions.append(sma1_prediction)
        sma12_predictions.append(sma12_prediction)
        arima_predictions.append(arima_prediction)
        price_history.append(float(actual_price))
        arima_history.loc[len(arima_history)] = float(actual_price)
    print("Rolling statistical forecasts completed.")

    # Fit the sequence model and compare held-out forecasts

    np.random.seed(42)
    tf.keras.utils.set_random_seed(42)
    try:
        tf.config.experimental.enable_op_determinism()
    except Exception:
        pass
    sequence_length = 12

    def create_lstm_sequences(scaled_values, sequence_length):
        X_sequences = []
        y_values = []
        for position in range(sequence_length, len(scaled_values)):
            X_sequences.append(scaled_values[position - sequence_length : position])
            y_values.append(scaled_values[position])
        return (np.array(X_sequences), np.array(y_values))

    def build_lstm_model(sequence_length):
        tf.keras.backend.clear_session()
        tf.keras.utils.set_random_seed(42)
        model = Sequential(
            [
                Input(shape=(sequence_length, 1)),
                LSTM(32),
                Dense(16, activation="relu"),
                Dense(1),
            ]
        )
        model.compile(optimizer="adam", loss="mean_squared_error")
        return model

    price_scaler = MinMaxScaler()
    scaled_training_data = price_scaler.fit_transform(
        training_data.to_numpy().reshape(-1, 1)
    )
    X_lstm_train, y_lstm_train = create_lstm_sequences(
        scaled_training_data, sequence_length
    )
    lstm_model = build_lstm_model(sequence_length)
    early_stopping = EarlyStopping(
        monitor="val_loss", patience=15, restore_best_weights=True
    )
    lstm_history_result = lstm_model.fit(
        X_lstm_train,
        y_lstm_train,
        epochs=200,
        batch_size=16,
        validation_split=0.2,
        shuffle=False,
        callbacks=[early_stopping],
        verbose=0,
    )
    print("LSTM epochs completed:", len(lstm_history_result.history["loss"]))

    plt.figure(figsize=(10, 6))
    plt.plot(
        lstm_history_result.history["loss"], label="Training loss", color="darkblue"
    )
    plt.plot(
        lstm_history_result.history["val_loss"],
        label="Validation loss",
        color="darkorange",
    )
    plt.title("LSTM Training and Validation Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Mean squared error on the scaled data")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("lstm_training_history.png", dpi=300, bbox_inches="tight")
    plt.show()

    lstm_price_history = training_data.astype(float).tolist()
    lstm_predictions = []
    for test_date, actual_price in testing_data.items():
        recent_prices = np.array(lstm_price_history[-sequence_length:]).reshape(-1, 1)
        scaled_recent_prices = price_scaler.transform(recent_prices)
        lstm_input = scaled_recent_prices.reshape(1, sequence_length, 1)
        scaled_prediction = lstm_model.predict(lstm_input, verbose=0)
        prediction = float(price_scaler.inverse_transform(scaled_prediction)[0, 0])
        lstm_predictions.append(prediction)
        lstm_price_history.append(float(actual_price))
    print("Rolling LSTM forecasts completed.")

    test_forecasts = pd.DataFrame(
        {
            "Actual": testing_data.values,
            "SMA(1)": sma1_predictions,
            "SMA(12)": sma12_predictions,
            "ARIMA/SARIMA": arima_predictions,
            "LSTM": lstm_predictions,
        },
        index=testing_data.index,
    )

    def calculate_forecast_metrics(actual_values, predicted_values):
        mae = mean_absolute_error(actual_values, predicted_values)
        rmse = np.sqrt(mean_squared_error(actual_values, predicted_values))
        return (mae, rmse)

    forecast_metric_rows = []
    for model_name in ["SMA(1)", "SMA(12)", "ARIMA/SARIMA", "LSTM"]:
        model_mae, model_rmse = calculate_forecast_metrics(
            test_forecasts["Actual"], test_forecasts[model_name]
        )
        forecast_metric_rows.append(
            {"Model": model_name, "MAE": model_mae, "RMSE": model_rmse}
        )
    forecast_metrics = pd.DataFrame(forecast_metric_rows)
    forecast_metrics = forecast_metrics.sort_values("RMSE").reset_index(drop=True)
    best_forecasting_model = forecast_metrics.loc[0, "Model"]
    print("Best model based on the lowest test RMSE:", best_forecasting_model)
    display(forecast_metrics.round(4))
    print("\nFirst five test forecasts:")
    display(test_forecasts.head().round(4))

    plt.figure(figsize=(15, 8))
    plt.plot(
        test_forecasts.index,
        test_forecasts["Actual"],
        color="black",
        linewidth=2.5,
        marker="o",
        label="Actual PG closing price",
    )
    plt.plot(
        test_forecasts.index, test_forecasts["SMA(1)"], linewidth=1.5, label="SMA(1)"
    )
    plt.plot(
        test_forecasts.index, test_forecasts["SMA(12)"], linewidth=1.5, label="SMA(12)"
    )
    plt.plot(
        test_forecasts.index,
        test_forecasts["ARIMA/SARIMA"],
        linewidth=1.5,
        label="ARIMA/SARIMA",
    )
    plt.plot(test_forecasts.index, test_forecasts["LSTM"], linewidth=1.5, label="LSTM")
    plt.title("One-Month-Ahead PG Forecasts Over the Test Period")
    plt.xlabel("Date")
    plt.ylabel("Closing price in US dollars")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("pg_test_forecasts.png", dpi=300, bbox_inches="tight")
    plt.show()
