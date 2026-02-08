import streamlit as st
import pandas as pd
import yfinance as yf
import datetime
from utils.plotly_figure import plotly_table, candlestick, close_chart, RSI, Moving_average, MACD

st.set_page_config(
    page_title="Stock Analysis",
    page_icon="📄",
    layout="wide",
)

st.title("Stock Analysis")

col1, col2, col3 = st.columns(3)

today = datetime.date.today()

with col1:
    ticker = st.text_input("Stock Ticker", "TSLA")
with col2:
    start_date = st.date_input("Choose Start Date", datetime.date(today.year - 1, today.month, today.day))
with col3:
    end_date = st.date_input("Choose End Date", datetime.date(today.year, today.month, today.day))

st.subheader(ticker)

try:
    stock = yf.Ticker(ticker)
    info = stock.info

    # Display company info with safe key access
    if 'longBusinessSummary' in info:
        st.write(info['longBusinessSummary'])
    if 'sector' in info:
        st.write("**Sector:**", info['sector'])
    if 'fullTimeEmployees' in info:
        st.write("**Full Time Employees:**", info['fullTimeEmployees'])
    if 'website' in info:
        st.write("**Website:**", info['website'])

    col1, col2 = st.columns(2)

    with col1:
        df = pd.DataFrame(index=['Market Cap', 'Beta', 'EPS', 'PE Ratio'])
        df[''] = [
            info.get("marketCap", "N/A"),
            info.get("beta", "N/A"),
            info.get("trailingEps", "N/A"),
            info.get('trailingPE', "N/A")
        ]
        fig_df = plotly_table(df)
        st.plotly_chart(fig_df, use_container_width=True)

    with col2:
        df = pd.DataFrame(index=['Quick Ratio', 'Revenue Per Share', 'Profit Margins', 'Debt To Equity', 'Return On Equity'])
        df[''] = [
            info.get("quickRatio", "N/A"),
            info.get("revenuePerShare", "N/A"),
            info.get("profitMargins", "N/A"),
            info.get("debtToEquity", "N/A"),
            info.get("returnOnEquity", "N/A")
        ]
        fig_df = plotly_table(df)
        st.plotly_chart(fig_df, use_container_width=True)

    data = yf.download(ticker, start=start_date, end=end_date, progress=False)

    if len(data) > 1:
        col1, col2, col3 = st.columns(3)
        daily_change = data['Close'].iloc[-1] - data['Close'].iloc[-2]
        col1.metric("Daily Change", str(round(float(data['Close'].iloc[-1]), 2)), str(round(float(daily_change), 2)))

        last_10_df = data.tail(10).sort_index(ascending=False).round(3)
        fig_df = plotly_table(last_10_df)

        st.write('#### Historical Data (Last 10 Days)')
        st.plotly_chart(fig_df, use_container_width=True)

        col1, col2, col3, col4, col5, col6, col7, col8, col9, col10, col11, col12 = st.columns([1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])

        num_period = ''
        with col1:
            if st.button('5D'):
                num_period = '5d'
        with col2:
            if st.button('1M'):
                num_period = '1mo'
        with col3:
            if st.button('6M'):
                num_period = '6mo'
        with col4:
            if st.button('YTD'):
                num_period = 'ytd'
        with col5:
            if st.button('1Y'):
                num_period = '1y'
        with col6:
            if st.button('5Y'):
                num_period = '5y'
        with col7:
            if st.button('MAX'):
                num_period = 'max'

        col1, col2, col3 = st.columns([1, 1, 4])
        with col1:
            chart_type = st.selectbox('Chart Type', ('Candle', 'Line'))
        with col2:
            if chart_type == 'Candle':
                indicators = st.selectbox('Indicator', ('RSI', 'MACD'))
            else:
                indicators = st.selectbox('Indicator', ('RSI', 'Moving Average', 'MACD'))

        ticker_ = yf.Ticker(ticker)
        data1 = ticker_.history(period='max')

        if num_period == '':
            num_period = '1y'

        if chart_type == 'Candle' and indicators == 'RSI':
            st.plotly_chart(candlestick(data1, num_period), use_container_width=True)
            st.plotly_chart(RSI(data1, num_period), use_container_width=True)

        if chart_type == 'Candle' and indicators == 'MACD':
            st.plotly_chart(candlestick(data1, num_period), use_container_width=True)
            st.plotly_chart(MACD(data1, num_period), use_container_width=True)

        if chart_type == 'Line' and indicators == 'RSI':
            st.plotly_chart(close_chart(data1, num_period), use_container_width=True)
            st.plotly_chart(RSI(data1, num_period), use_container_width=True)

        if chart_type == 'Line' and indicators == 'Moving Average':
            st.plotly_chart(Moving_average(data1, num_period), use_container_width=True)

        if chart_type == 'Line' and indicators == 'MACD':
            st.plotly_chart(close_chart(data1, num_period), use_container_width=True)
            st.plotly_chart(MACD(data1, num_period), use_container_width=True)
    else:
        st.warning("Not enough data available for the selected date range.")

except Exception as e:
    st.error(f"Error loading stock data: {str(e)}")
