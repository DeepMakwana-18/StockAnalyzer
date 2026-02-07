# #importing Libraries
# import datetime
# from datetime import date, timedelta
# import streamlit as st
# import numpy as np
# import pandas as pd
# import pandas_datareader.data as web
# import yfinance as yf
# import capm_functions


# st.set_page_config(page_title = "CAPM",
#     page_icon = "chart_with_upwards_trend",
#     layout = 'wide')

# st.title("Capital Asset Pricing Model")


# #getting input from user 

# col1, col2 = st.columns([1,1])
# with col1:
#     stocks_list = st.multiselect("Choose 4 Stocks", ('TSLA','AAPL','NFLX','MSFT','MGM','AMZN','NVDA','GOOGL'),['TSLA','AAPL','AMZN','GOOGL'])

# with col2:  
#     years = st.number_input("Number of Years",1,10)


# #downloading data for SP500
# try:
#     end = date.today()
#     start = end - timedelta(days=years * 365)
#     SP500 = web.DataReader(['sp500'], 'fred', start, end)

#     stocks_df = pd.DataFrame()

#     for stock in stocks_list:
#         data = yf.download(stock, start=start, end=end)
#         stocks_df[stock] = data['Close']



#     # Reset index
#     stocks_df.reset_index(inplace=True)
#     SP500.reset_index(inplace=True)

#     # Rename columns
#     SP500.columns = ['Date', 'sp500']

#     # Merge stock data with market data
#     merged_df = pd.merge(stocks_df, SP500, on='Date', how='inner')

#     st.subheader("Merged Stock & Market Data")
#     st.dataframe(merged_df.head())


#     col1, col2 = st.columns([1,1])
#     with col1:
#         st.markdown("### DataFrame Head")
#         st.dataframe(stocks_df.head(), use_container_width= True)
#     with col2:
#         st.markdown("### DataFrame Tail")
#         st.dataframe(stocks_df.tail(), use_container_width= True)



#     col1, col2 = st.columns([1,1])

#     with col1:
#         st.markdown("### Price of all the Stocks")
#         st.plotly_chart(capm_functions.interactive_plot(stocks_df))

#     with col2:
#         st.markdown("### Price of all the Stocks (After Normalizing)")
#         st.plotly_chart(capm_functions.interactive_plot(capm_functions.normalize(stocks_df)))

#     stocks_daily_return = capm_functions.daily_returns(stocks_df)
#     print(stocks_daily_return.head())

#     beta = {}
#     alpha = {}

#     for i in stocks_daily_return.columns:
#         if i != 'Date' and i != 'sp500':
#             b, a = capm_functions.calculate_beta(stocks_daily_return, i)

#             beta[i] = b
#             alpha[i] = a
#     print(beta, alpha)

#     beta_df = pd.DataFrame(columns=['Stock','Beta Value'])
#     beta_df['Stock'] = beta.keys()
#     beta_df['Beta Value'] = [str(round(i,2)) for i in beta.values()]

#     with col1:
#         st.markdown('###Calculated Beta Value')
#         st.dataframe(beta_df,use_container_width = True)

#     rf = 0
#     rm = stocks_daily_return['sp500'].mean()*252

#     return_df = pd.DataFrame()
#     return_value = []
#     for stock, value in beta.items():
#         return_value.append(str(round(rf+(value*(rm-rf)),2)))
#     return_df['Stock'] = stocks_list

#     return_df['Return Value'] = return_value


#     with col2:
#         st.markdown('### Calculated Return using CAPM')
#         st.dataframe(return_df, use_container_width=True)


# except:
#     st.write("Please Select valid input")


# ==============================
# Import libraries
# ==============================
from datetime import date, timedelta
import streamlit as st
import numpy as np
import pandas as pd
import pandas_datareader.data as web
import yfinance as yf
import capm_functions

def app():
    st.title("Capital Asset Pricing Model")

    # ==============================
    # User input
    # ==============================
    col1, col2 = st.columns(2)

    with col1:
        stocks_list = st.multiselect(
            "Choose up to 4 Stocks",
            ('TSLA','AAPL','NFLX','MSFT','MGM','AMZN','NVDA','GOOGL'),
            ['TSLA','AAPL','AMZN','GOOGL']
        )

    with col2:
        years = st.number_input("Number of Years", 1, 10, value=5)

    if not stocks_list:
        st.warning("Please select at least one stock.")
        return

    # ==============================
    # Download data
    # ==============================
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

    # ==============================
    # Prepare data for merge
    # ==============================
    stocks_df.reset_index(inplace=True)
    sp500.reset_index(inplace=True)

    sp500.columns = ['Date', 'SP500']

    merged_df = pd.merge(stocks_df, sp500, on='Date', how='inner')

    st.subheader("Merged Price Data")
    st.dataframe(merged_df.head(), use_container_width=True)


    # ==============================
    # Visualizations
    # ==============================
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

    # ==============================
    # Daily returns (decimal form)
    # ==============================
    returns_df = capm_functions.daily_returns(merged_df)

    # ==============================
    # Beta calculation
    # ==============================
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

    # ==============================
    # CAPM expected return
    # ==============================
    rf = 0.02
    rm = returns_df['SP500'].mean() * 252

    return_df = pd.DataFrame({
        'Stock': beta.keys(),
        'Expected Return': [
            round(rf + b * (rm - rf), 4) for b in beta.values()
        ]
    })

    st.subheader("Expected Annual Return (CAPM)")
    st.dataframe(return_df, use_container_width=True)


if __name__ == "__main__":
    st.set_page_config(
        page_title="CAPM",
        page_icon="📈",
        layout="wide"
    )
    app()
