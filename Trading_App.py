import streamlit as st

st.set_page_config(
    page_title="Stock Analyzer",
    page_icon="📊",
    layout="wide"
)

st.title("Trading Guide App 📊")

st.header("We provide the Greatest platform for you to collect all information prior to investing in stocks.")

st.image("app.jpg")

st.markdown("### We provide the following services:")

st.markdown("### ✓ One: Stock Analysis")
st.write("Through this page, you can see all the information about stock including price charts, technical indicators, and company fundamentals.")

st.markdown("### ✓ Two: Stock Prediction")
st.write("You can explore predicted closing prices for the next 30 days based on historical stock data and advanced forecasting models.")

st.markdown("### ✓ Three: CAPM Return")
st.write("Discover how the Capital Asset Pricing Model (CAPM) calculates the expected return of different stocks based on their risk.")

st.markdown("### ✓ Four: CAPM Beta")
st.write("Calculates Beta and Expected Return for Individual Stocks using market returns.")

st.markdown("---")
st.markdown("👈 **Select a page from the sidebar to get started!**")