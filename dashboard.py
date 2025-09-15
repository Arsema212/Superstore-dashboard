import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import streamlit as st


df = pd.read_csv("Sample - Superstore.csv", encoding="latin1")
df['Order Date'] = pd.to_datetime(df['Order Date'])
df['Profit Margin'] = df['Profit'] / df['Sales']

# ------------------------
# Sidebar Filters
st.sidebar.header("🔎 Filters")

# Region filter
regions = df['Region'].unique()
selected_region = st.sidebar.multiselect("Select Region(s):", regions, default=regions)

# Category filter
categories = df['Category'].unique()
selected_category = st.sidebar.multiselect("Select Category(s):", categories, default=categories)

# State filter
states = df['State'].unique()
selected_state = st.sidebar.multiselect("Select State(s):", states, default=states)


# Filter the dataframe based on selection
filtered_df = df[
    (df['Region'].isin(selected_region)) &
    (df['Category'].isin(selected_category)) &
    (df['State'].isin(selected_state))
]

# Sidebar date range filter
st.sidebar.subheader("📅 Date Range")
min_date = df['Order Date'].min()
max_date = df['Order Date'].max()

date_range = st.sidebar.date_input("Select Date Range:", [min_date, max_date])

# Apply date filter
filtered_df = filtered_df[
    (filtered_df['Order Date'] >= pd.to_datetime(date_range[0])) &
    (filtered_df['Order Date'] <= pd.to_datetime(date_range[1]))
]


#KPI section
total_sales = filtered_df['Sales'].sum()
total_profit = filtered_df['Profit'].sum()
avg_margin = filtered_df['Profit Margin'].mean()
total_orders = filtered_df['Order ID'].nunique()


region_sales = filtered_df.groupby('Region')['Sales'].sum().sort_values(ascending=False)

monthly_sales = filtered_df.groupby(df['Order Date'].dt.to_period('M'))['Sales'].sum().reset_index()
monthly_sales['Order Date'] = monthly_sales['Order Date'].astype(str)

top_products = filtered_df.groupby('Product Name')['Sales'].sum().sort_values(ascending=False).head(10)

#Sales by State
state_sales = filtered_df.groupby('State')['Sales'].sum().sort_values(ascending=False).head(15)


# Sales by Category
category_sales = filtered_df.groupby('Category')['Sales'].sum().sort_values(ascending=False)

# Profit vs Sales scatter data
profit_sales = filtered_df[['Sales', 'Profit', 'Category']]


st.title("📊 Sales Dashboard")

# ------------------------
# KPIs Section
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Sales", f"${total_sales:,.0f}")
col2.metric("Total Profit", f"${total_profit:,.0f}")
col3.metric("Avg Profit Margin", f"{avg_margin:.2%}")
col4.metric("Total Orders", f"{total_orders:,}")


# ------------------------
# Region Sales
fig_region = px.bar(region_sales, title="Sales by Region")
fig_region.update_traces(marker_color='teal')

# ------------------------
# Monthly Sales Trend
fig_trend = px.line(monthly_sales, x='Order Date', y='Sales', title="Monthly Sales Trend")


# ------------------------
# Top Products
fig_products = px.bar(top_products, x=top_products.index, y=top_products.values, title="Top 10 Products")
fig_products.update_traces(marker_color='royalblue')

# ------------------------
# Category Sales
fig_category = px.bar(category_sales, x=category_sales.index, y=category_sales.values, title="Sales by Category")
fig_category.update_traces(marker_color='indianred')

# ------------------------
# Sales By State
fig_state = px.bar(state_sales, x=state_sales.index, y=state_sales.values, title="Top 15 States by Sales")


# ------------------------
# Profit vs Sales Scatter
# Use filtered_df (or df) so it respects your sidebar filters
fig_scatter = px.scatter(
    filtered_df,
    x='Sales',
    y='Profit',
    color='Category',
    size='Sales',
    hover_name='Product Name',        # shows product name prominently
    hover_data=['State', 'Order ID'], # add any other columns that exist
    title="Profit vs Sales (by order/product)"
)



tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Trends", "Geography", "Products"])

with tab1:
    st.subheader("📊 Region Sales")
    st.plotly_chart(fig_region, key="region")

with tab2:
    st.subheader("📈 Monthly Sales Trend")
    st.plotly_chart(fig_trend, key="trend")

with tab3:
    st.subheader("🌍 Sales by State")
    st.plotly_chart(fig_state, key="state")

with tab4:
    st.subheader("🛒 Top Products & Profit vs Sales")
    st.plotly_chart(fig_products, key="products")
    st.plotly_chart(fig_scatter, key="scatter")

st.markdown("---")
st.markdown("📌 Built with ❤️ by Arse | Data Analysis Portfolio Project")
