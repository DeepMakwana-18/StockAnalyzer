import streamlit as st
import pandas as pd
from utils.model_train import get_data, get_rolling_mean, get_differencing_order, scaling, evaluate_model, get_forecast, inverse_scaling
from utils.plotly_figure import plotly_table, Moving_average_forecast

st.set_page_config(
    page_title="Stock Prediction",
    page_icon="📉",
    layout="wide"
)

st.title("Stock Prediction")

col1, col2, col3 = st.columns(3)

with col1:
    ticker = st.text_input('Stock Ticker', 'AAPL')

st.subheader('Predicting Next 30 days Close Price for: ' + ticker)

try:
    with st.spinner("Loading data and training model..."):
        close_price = get_data(ticker)
        
        if close_price.empty or len(close_price) < 60:
            st.error("Not enough historical data available for prediction. Please try a different ticker.")
        else:
            rolling_price = get_rolling_mean(close_price)
            differencing_order = get_differencing_order(rolling_price)
            scaled_data, scaler = scaling(rolling_price)
            
            rmse = evaluate_model(scaled_data, differencing_order)
            st.write("**Model RMSE Score:**", rmse)
            
            forecast = get_forecast(scaled_data, differencing_order)
            forecast['Close'] = inverse_scaling(scaler, forecast['Close'])
            
            st.write('##### Forecast Data (Next 30 Days)')
            fig_tail = plotly_table(forecast.sort_index(ascending=True).round(3))
            fig_tail.update_layout(height=220)
            st.plotly_chart(fig_tail, use_container_width=True)
            
            forecast = pd.concat([rolling_price, forecast])
            st.plotly_chart(Moving_average_forecast(forecast.iloc[150:]), use_container_width=True)

except Exception as e:
    st.error(f"Error during prediction: {str(e)}")
    st.info("Please ensure you entered a valid stock ticker and try again.")
