from datetime import date, timedelta
import streamlit as st
import numpy as np
import pandas as pd
import pandas_datareader.data as web
import yfinance as yf
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="CAPM Beta",
    page_icon="📊",
    layout="wide"
)

st.title("CAPM Beta Calculator")
st.markdown("Calculate Beta and Expected Return for individual stocks using S&P 500 (^GSPC) as the market benchmark.")

# User input
col1, col2, col3 = st.columns(3)

with col1:
    ticker = st.text_input("Enter Stock Ticker", "AAPL")

with col2:
    years = st.number_input("Number of Years", 1, 10, value=3)

with col3:
    rf_rate = st.number_input("Risk-Free Rate (%)", 0.0, 10.0, value=2.0, step=0.1) / 100


def calculate_beta(stock_returns, market_returns):
    """Calculate Beta using covariance/variance method"""
    covariance = np.cov(stock_returns, market_returns)[0, 1]
    market_variance = np.var(market_returns)
    beta = covariance / market_variance
    return beta


def calculate_alpha(stock_returns, market_returns, beta):
    """Calculate Alpha (Jensen's Alpha)"""
    alpha = np.mean(stock_returns) - beta * np.mean(market_returns)
    return alpha


if st.button("Calculate Beta", type="primary"):
    try:
        with st.spinner("Fetching data and calculating..."):
            # Date range
            end = date.today()
            start = end - timedelta(days=years * 365)

            # Download stock data
            stock_data = yf.download(ticker, start=start, end=end, progress=False)
            
            if stock_data.empty:
                st.error(f"No data found for ticker '{ticker}'. Please check the symbol.")
            else:
                # Download S&P 500 data using ^GSPC
                market_data = yf.download("^GSPC", start=start, end=end, progress=False)

                # Get adjusted close prices
                if 'Adj Close' in stock_data.columns:
                    stock_prices = stock_data['Adj Close']
                else:
                    stock_prices = stock_data['Close']

                if 'Adj Close' in market_data.columns:
                    market_prices = market_data['Adj Close']
                else:
                    market_prices = market_data['Close']

                # Calculate daily returns
                stock_returns = stock_prices.pct_change().dropna()
                market_returns = market_prices.pct_change().dropna()

                # Align data
                aligned_data = pd.DataFrame({
                    'Stock': stock_returns,
                    'Market': market_returns
                }).dropna()

                # Calculate Beta
                beta = calculate_beta(aligned_data['Stock'].values, aligned_data['Market'].values)
                alpha = calculate_alpha(aligned_data['Stock'].values, aligned_data['Market'].values, beta)

                # Calculate expected return using CAPM
                market_annual_return = aligned_data['Market'].mean() * 252
                expected_return = rf_rate + beta * (market_annual_return - rf_rate)

                # Display results
                st.markdown("---")
                st.subheader("Results")

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Beta (β)", f"{beta:.4f}")
                    if beta > 1:
                        st.caption("Higher volatility than market")
                    elif beta < 1:
                        st.caption("Lower volatility than market")
                    else:
                        st.caption("Same volatility as market")

                with col2:
                    st.metric("Alpha (α)", f"{alpha * 252:.4f}")
                    st.caption("Annualized excess return")

                with col3:
                    st.metric("Expected Annual Return", f"{expected_return * 100:.2f}%")
                    st.caption("Based on CAPM")

                with col4:
                    st.metric("Market Annual Return", f"{market_annual_return * 100:.2f}%")
                    st.caption("S&P 500 average")

                # Beta interpretation
                st.markdown("---")
                st.subheader("Beta Interpretation")

                if beta < 0:
                    interpretation = "**Negative Beta**: The stock moves inversely to the market. This is rare and typically found in hedging instruments."
                elif beta == 0:
                    interpretation = "**Zero Beta**: The stock has no correlation with the market. Its returns are independent of market movements."
                elif beta < 1:
                    interpretation = f"**Defensive Stock (β = {beta:.2f})**: Less volatile than the market. A 1% market move results in approximately {beta:.2f}% stock move."
                elif beta == 1:
                    interpretation = "**Market-Neutral (β = 1)**: The stock moves in line with the market."
                else:
                    interpretation = f"**Aggressive Stock (β = {beta:.2f})**: More volatile than the market. A 1% market move results in approximately {beta:.2f}% stock move."

                st.markdown(interpretation)

                # Scatter plot with regression line
                st.markdown("---")
                st.subheader("Stock vs Market Returns")

                fig = px.scatter(
                    aligned_data,
                    x='Market',
                    y='Stock',
                    labels={'Market': 'S&P 500 Daily Returns', 'Stock': f'{ticker} Daily Returns'},
                    title=f'{ticker} vs S&P 500 Returns (Beta = {beta:.4f})'
                )

                # Add regression line
                x_line = np.linspace(aligned_data['Market'].min(), aligned_data['Market'].max(), 100)
                y_line = alpha + beta * x_line
                fig.add_trace(go.Scatter(
                    x=x_line,
                    y=y_line,
                    mode='lines',
                    name=f'Regression (β={beta:.2f})',
                    line=dict(color='red', width=2)
                ))

                fig.update_layout(
                    height=500,
                    plot_bgcolor='white',
                    paper_bgcolor='#f8fafd'
                )

                st.plotly_chart(fig, use_container_width=True)

                # Price comparison chart
                st.subheader("Price Comparison (Normalized)")

                normalized_stock = stock_prices / stock_prices.iloc[0] * 100
                normalized_market = market_prices / market_prices.iloc[0] * 100

                comparison_df = pd.DataFrame({
                    ticker: normalized_stock,
                    'S&P 500': normalized_market
                }).dropna()

                fig2 = px.line(
                    comparison_df,
                    title=f'{ticker} vs S&P 500 (Normalized to 100)',
                    labels={'value': 'Normalized Price', 'variable': 'Asset'}
                )

                fig2.update_layout(
                    height=400,
                    plot_bgcolor='white',
                    paper_bgcolor='#f8fafd',
                    legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
                )

                st.plotly_chart(fig2, use_container_width=True)

                # Summary statistics
                st.markdown("---")
                st.subheader("Summary Statistics")

                stats_df = pd.DataFrame({
                    'Metric': ['Daily Mean Return', 'Daily Std Dev', 'Annual Mean Return', 'Annual Std Dev', 'Sharpe Ratio'],
                    ticker: [
                        f"{aligned_data['Stock'].mean() * 100:.4f}%",
                        f"{aligned_data['Stock'].std() * 100:.4f}%",
                        f"{aligned_data['Stock'].mean() * 252 * 100:.2f}%",
                        f"{aligned_data['Stock'].std() * np.sqrt(252) * 100:.2f}%",
                        f"{(aligned_data['Stock'].mean() * 252 - rf_rate) / (aligned_data['Stock'].std() * np.sqrt(252)):.4f}"
                    ],
                    'S&P 500': [
                        f"{aligned_data['Market'].mean() * 100:.4f}%",
                        f"{aligned_data['Market'].std() * 100:.4f}%",
                        f"{aligned_data['Market'].mean() * 252 * 100:.2f}%",
                        f"{aligned_data['Market'].std() * np.sqrt(252) * 100:.2f}%",
                        f"{(aligned_data['Market'].mean() * 252 - rf_rate) / (aligned_data['Market'].std() * np.sqrt(252)):.4f}"
                    ]
                })

                st.dataframe(stats_df, use_container_width=True, hide_index=True)

    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.info("Please ensure you entered a valid stock ticker and try again.")

# Information section
st.markdown("---")
st.markdown("""
### About CAPM Beta

**Beta (β)** measures a stock's volatility relative to the market. It's a key component of the Capital Asset Pricing Model (CAPM).

**CAPM Formula:**
$$E(R_i) = R_f + β_i(E(R_m) - R_f)$$

Where:
- $E(R_i)$ = Expected return of the investment
- $R_f$ = Risk-free rate
- $β_i$ = Beta of the investment
- $E(R_m)$ = Expected market return

**Beta Values:**
- β < 0: Inversely correlated with market (rare)
- β = 0: No correlation with market
- 0 < β < 1: Less volatile than market (defensive)
- β = 1: Same volatility as market
- β > 1: More volatile than market (aggressive)
""")
