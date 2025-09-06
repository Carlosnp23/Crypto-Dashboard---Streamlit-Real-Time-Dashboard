import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import datetime, timedelta
import numpy as np
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="🚀 Crypto Dashboard", layout="wide")

# ------------------------------
# Automatic refresh every 5 seconds
# ------------------------------
st_autorefresh(interval=5000, key="crypto_refresh")

# ------------------------------
# Load cryptocurrency data
# ------------------------------
@st.cache_data(ttl=5)
def load_crypto_data():
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 7,
        "page": 1
    }
    response = requests.get(url, params=params)
    data = response.json()

    df = pd.DataFrame(data)
    df = df[['id', 'name', 'symbol', 'current_price', 'market_cap', 'total_volume', 'price_change_percentage_24h', 'image']]
    df.rename(columns={
        'name':'Crypto',
        'current_price':'Price',
        'market_cap':'Market Cap',
        'total_volume':'Volume',
        'price_change_percentage_24h':'Change 24h',
        'symbol':'Symbol',
        'image':'Logo'
    }, inplace=True)

    # Simulated 24h historical data
    records = []
    for _, row in df.iterrows():
        base_price = row['Price']
        for h in range(24):
            records.append({
                'Crypto': row['Crypto'],
                'Date': datetime.now() - timedelta(hours=23-h),
                'Price': base_price * (1 + np.random.normal(0, 0.01))
            })
    df_hist = pd.DataFrame(records)
    return df, df_hist

# Load latest data
df_latest, df_hist = load_crypto_data()

# ------------------------------
# Sidebar - Filters
# ------------------------------
st.sidebar.header("Filters")
crypto_filter = st.sidebar.multiselect(
    "Select cryptocurrencies",
    options=df_latest["Crypto"].unique(),
    default=df_latest["Crypto"].unique()
)

filtered_df_hist = df_hist[df_hist['Crypto'].isin(crypto_filter)]
filtered_df_latest = df_latest[df_latest['Crypto'].isin(crypto_filter)]

# ------------------------------
# Function to format values as USD
# ------------------------------
def format_dollar(value):
    return f"${value:,.2f}"

# ------------------------------
# Dashboard Title with local time
# ------------------------------
now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
title_col, clock_col = st.columns([5, 1])
with title_col:
    st.markdown("# 🚀 Crypto Dashboard")
with clock_col:
    st.markdown(f"**Local Time:** {now}")

# ------------------------------
# Top metrics with logos
# ------------------------------
st.subheader("Top 7 Cryptocurrencies")
cols = st.columns(len(filtered_df_latest))
for idx, row in filtered_df_latest.iterrows():
    with cols[idx]:
        st.image(row['Logo'], width=50)
        st.markdown(f"**{row['Crypto']}**")
        st.metric(
            "Price",
            format_dollar(row['Price']),
            f"{row['Change 24h']:.2f}%"
        )

# ------------------------------
# Price over time (line chart)
# ------------------------------
st.subheader("📈 Prices over last 24 hours")
fig_line = px.line(
    filtered_df_hist, x="Date", y="Price", color="Crypto",
    line_shape='spline', markers=True, template="plotly_dark"
)
fig_line.update_yaxes(tickprefix="$", separatethousands=True)
st.plotly_chart(fig_line, use_container_width=True)

# ------------------------------
# Market Cap Bar Chart
# ------------------------------
st.subheader("💰 Market Capitalization")
fig_bar = px.bar(
    filtered_df_latest, x="Crypto", y="Market Cap", color="Crypto",
    text="Market Cap", template="plotly_dark"
)
fig_bar.update_traces(texttemplate='$%{text:,.2f}')
st.plotly_chart(fig_bar, use_container_width=True)

# ------------------------------
# Scatter Plot: Price vs Volume
# ------------------------------
st.subheader("🔹 Price vs Volume")
fig_scatter = px.scatter(
    filtered_df_latest, x="Volume", y="Price", size="Market Cap",
    color="Crypto", hover_name="Crypto", template="plotly_dark"
)
fig_scatter.update_traces(hovertemplate='%{hovertext}<br>Price: %{y:$,.2f}<br>Volume: %{x:$,.2f}')
st.plotly_chart(fig_scatter, use_container_width=True)

# ------------------------------
# Raw Data Table
# ------------------------------
with st.expander("Show raw data"):
    df_display = filtered_df_latest.copy()
    df_display['Price'] = df_display['Price'].apply(format_dollar)
    df_display['Market Cap'] = df_display['Market Cap'].apply(format_dollar)
    df_display['Volume'] = df_display['Volume'].apply(format_dollar)
    st.dataframe(df_display)

# ------------------------------
# Weather Information
# ------------------------------
st.subheader("🌦 Current Weather in Toronto")
API_KEY = "d94c95be52ef0b2de643d785644603f2"
city = "Toronto"
try:
    url_weather = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url_weather)
    data = response.json()
    temp = data['main']['temp']
    description = data['weather'][0]['description']
    icon_code = data['weather'][0]['icon']
    icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
except:
    st.warning("Weather API could not be loaded. Showing sample data.")
    temp = 22
    description = "clear sky"
    icon_url = "https://openweathermap.org/img/wn/01d@2x.png"

col1, col2 = st.columns([1, 2])
with col1:
    if icon_url:
        st.image(icon_url, width=100)
with col2:
    st.markdown(f"**City:** {city}")
    st.markdown(f"**Temperature:** {temp} °C")
    st.markdown(f"**Weather:** {description.capitalize()}")

# ------------------------------
# Exit Section
# ------------------------------
st.subheader("Exit")
if st.button("Stop App"):
    st.warning("To stop the app, press Ctrl + C in the terminal.")
