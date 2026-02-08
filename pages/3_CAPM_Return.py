from datetime import date, timedelta
import streamlit as st
import numpy as np
import pandas as pd
import pandas_datareader.data as web
import yfinance as yf
import capm_functions

st.set_page_config(
    page_title="CAPM Return",
    page_icon="📈",
    layout="wide"
)

st.title("Capital Asset Pricing Model - Expected Return")

# User input
col1, col2 = st.columns(2)

with col1:
    stocks_list = st.multiselect(
        "Choose up to 4 Stocks",
        ('TSLA', 'AAPL', 'NFLX', 'MSFT', 'MGM', 'AMZN', 'NVDA', 'GOOGL'),
        ['TSLA', 'AAPL', 'AMZN', 'GOOGL']
    )

with col2:
    years = st.number_input("Number of Years", 1, 10, value=5)

if not stocks_list:
    st.warning("Please select at least one stock.")
else:
    try:
        # Download data
        end = date.today()
        start = end - timedelta(days=years * 365)

        # Market data
        sp500 = web.DataReader('sp500', 'fred', start, end)

        # Stock data
        stocks_df = pd.DataFrame()

        for stock in stocks_list:
            data = yf.download(stock, start=start, end=end, progress=False)
            if 'Adj Close' in data.columns:
                stocks_df[stock] = data['Adj Close']
            else:
                stocks_df[stock] = data['Close']

        # Prepare data for merge
        stocks_df.reset_index(inplace=True)
        sp500.reset_index(inplace=True)
        sp500.columns = ['Date', 'SP500']

        merged_df = pd.merge(stocks_df, sp500, on='Date', how='inner')

        st.subheader("Merged Price Data")
        st.dataframe(merged_df.head(), use_container_width=True)

        # Visualizations
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Stock Prices")
            st.plotly_chart(capm_functions.interactive_plot(stocks_df))

        with col2:
            st.markdown("### Normalized Prices")
            st.plotly_chart(
                capm_functions.interactive_plot(
                    capm_functions.normalize(stocks_df)
                )
            )

        # Daily returns (decimal form)
        returns_df = capm_functions.daily_returns(merged_df)

        # Beta calculation
        beta = {}
        alpha = {}

        for stock in stocks_list:
            b, a = capm_functions.calculate_beta(returns_df, stock)
            beta[stock] = b
            alpha[stock] = a

        beta_df = pd.DataFrame({
            'Stock': beta.keys(),
            'Beta': np.round(list(beta.values()), 2)
        })

        st.subheader("Beta Values")
        st.dataframe(beta_df, use_container_width=True)

        # CAPM expected return
        rf = 0.02  # Risk-free rate (2%)
        rm = returns_df['SP500'].mean() * 252

        return_df = pd.DataFrame({
            'Stock': beta.keys(),
            'Expected Return': [
                round(rf + b * (rm - rf), 4) for b in beta.values()
            ]
        })

        st.subheader("Expected Annual Return (CAPM)")
        st.dataframe(return_df, use_container_width=True)

    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.info("Please ensure you have valid stock selections and try again.")
