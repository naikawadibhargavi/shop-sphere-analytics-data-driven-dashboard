import streamlit as st
import pandas as pd
import psycopg2

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="E-Commerce Dashboard", layout="wide")

# -------------------------------
# LOAD DATA (DIRECT CONNECTION)
# -------------------------------
@st.cache_data
def load_data():
    conn = psycopg2.connect(
        host="127.0.0.1",
        database="postgres",
        user="postgres",
        password="postgres123",
        port="5432"
    )

    df = pd.read_sql("SELECT * FROM fact_orders", conn)
    conn.close()

    df['order_date'] = pd.to_datetime(df['order_date'])

    return df

df = load_data()

# -------------------------------
# TITLE
# -------------------------------
st.title("🛒 E-Commerce Analytics Dashboard")

# -------------------------------
# FILTERS
# -------------------------------
st.sidebar.header("Filters")

min_date = df['order_date'].min().date()
max_date = df['order_date'].max().date()

start_date = st.sidebar.date_input("Start Date", min_date)
end_date = st.sidebar.date_input("End Date", max_date)

customer_list = sorted(df['customer_id'].dropna().unique())
product_list = sorted(df['product_id'].dropna().unique())

customer_filter = st.sidebar.selectbox("Customer", ["All"] + customer_list)
product_filter = st.sidebar.selectbox("Product", ["All"] + product_list)

# -------------------------------
# APPLY FILTERS
# -------------------------------
filtered_df = df[
    (df['order_date'].dt.date >= start_date) &
    (df['order_date'].dt.date <= end_date)
].copy()

if customer_filter != "All":
    filtered_df = filtered_df[filtered_df['customer_id'] == customer_filter]

if product_filter != "All":
    filtered_df = filtered_df[filtered_df['product_id'] == product_filter]

# -------------------------------
# KPIs
# -------------------------------
revenue = (filtered_df['price'] * filtered_df['quantity']).sum()
orders = filtered_df['order_id'].nunique()
aov = revenue / orders if orders else 0

c1, c2, c3 = st.columns(3)
c1.metric("Revenue", f"${revenue:,.2f}")
c2.metric("Orders", orders)
c3.metric("Avg Order Value", f"${aov:,.2f}")

st.markdown("---")

# -------------------------------
# CHARTS
# -------------------------------
col1, col2 = st.columns(2)

daily = filtered_df.groupby('order_date')['price'].sum()
with col1:
    st.subheader("Daily Revenue")
    st.line_chart(daily)

filtered_df['month'] = filtered_df['order_date'].dt.to_period('M').astype(str)
monthly = filtered_df.groupby('month')['price'].sum()

with col2:
    st.subheader("Monthly Revenue")
    st.bar_chart(monthly)

# -------------------------------
# SEGMENTATION
# -------------------------------
customer_spend = filtered_df.groupby('customer_id')['price'].sum()

def segment(x):
    if x > 1000:
        return "High"
    elif x > 500:
        return "Medium"
    else:
        return "Low"

segments = customer_spend.apply(segment).value_counts()

st.subheader("Customer Segments")
st.bar_chart(segments)

# -------------------------------
# DOWNLOAD
# -------------------------------
csv = filtered_df.to_csv(index=False)
st.download_button("Download CSV", csv, "data.csv", "text/csv")