import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="Sales & Revenue Analysis Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales & Revenue Analysis Dashboard")
st.markdown("Build insights, track KPIs, and visualize trends effortlessly.")
st.markdown("---")

# 2. Key Feature: Data Import (Sidebar File Uploader)
st.sidebar.header("📁 Upload Your Data")
uploaded_file = st.sidebar.file_uploader(
    "Upload an Excel or CSV file", 
    type=["csv", "xlsx"]
)

# Load data helper function
@st.cache_data
def load_data(file):
    if file.name.endswith('.csv'):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)
    
    # Ensure Date column is in datetime format if it exists
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
    return df

# Default back to mock data if no file is uploaded
# Default back to mock data if no file is uploaded
if uploaded_file is not None:
    try:
        df = load_data(uploaded_file)
        st.success("File successfully loaded!")
    except Exception as e:
        st.error(f"Error loading uploaded file: {e}")
        st.stop()
else:
    try:
        df = pd.read_csv("mock_data.csv")
        # Double check if the read returned an empty dataframe structure
        if df.empty:
            raise ValueError("The mock_data.csv file is empty.")
        df['Date'] = pd.to_datetime(df['Date'])
        st.info("Showing sample mock data. Upload your own file in the sidebar to analyze customized data.")
    except Exception as e:
        st.error("🚨 Could not read 'mock_data.csv'. Please make sure it contains valid data and is saved properly.")
        st.info("Tip: Open 'mock_data.csv' in VS Code, paste the sample data, and press Ctrl+S to save it.")
        st.stop()
# 3. Key Feature: Filters & Slicers (Sidebar)
st.sidebar.header("🔍 Filter Options")

# Category Filter
if 'Category' in df.columns:
    categories = st.sidebar.multiselect(
        "Select Category:",
        options=df['Category'].unique(),
        default=df['Category'].unique()
    )
    df = df[df['Category'].isin(categories)]

# Product Filter
if 'Product' in df.columns:
    products = st.sidebar.multiselect(
        "Select Product:",
        options=df['Product'].unique(),
        default=df['Product'].unique()
    )
    df = df[df['Product'].isin(products)]

# 4. Key Feature: KPI Metrics (Total Sales, Revenue)
st.subheader("📈 Key Performance Indicators")
col1, col2, col3 = st.columns(3)

if 'Revenue' in df.columns:
    total_revenue = df['Revenue'].sum()
    col1.metric("Total Revenue", f"${total_revenue:,.2f}")

if 'Sales' in df.columns:
    total_sales = df['Sales'].sum()
    col2.metric("Total Units Sold", f"{total_sales:,}")

if 'Revenue' in df.columns and 'Sales' in df.columns:
    avg_order_val = total_revenue / total_sales if total_sales > 0 else 0
    col3.metric("Avg Revenue Per Unit", f"${avg_order_val:,.2f}")

st.markdown("---")

# 5. Key Feature: Charts & Visualizations
st.subheader("📊 Interactive Data Visualizations")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("#### Revenue Trends Over Time")
    if 'Date' in df.columns and 'Revenue' in df.columns:
        # Group by date to aggregate data points cleanly
        df_trend = df.groupby('Date')['Revenue'].sum().reset_index()
        fig_trend = px.line(df_trend, x='Date', y='Revenue', markers=True, template="plotly_white")
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.warning("Please ensure 'Date' and 'Revenue' columns exist to view trends.")

with chart_col2:
    st.markdown("#### Top-Performing Products (by Revenue)")
    if 'Product' in df.columns and 'Revenue' in df.columns:
        df_product = df.groupby('Product')['Revenue'].sum().reset_index().sort_values(by='Revenue', ascending=False)
        fig_bar = px.bar(df_product, x='Product', y='Revenue', color='Product', template="plotly_white")
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.warning("Please ensure 'Product' and 'Revenue' columns exist to view product performance.")

# 6. Raw Data Preview Drawer
with st.expander("👀 View Raw Filtered Dataset"):
    st.dataframe(df, use_container_width=True)