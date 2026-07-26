import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Real Estate Market Analysis",
    page_icon="🏠",
    layout="wide"
)

# ==========================================
# DATA LOADING & PREPROCESSING
# ==========================================
@st.cache_data
def load_data():
    df = pd.read_csv("realestate_data.csv")
    
    # Map headers to standard internal processing names (matching analytics.py)
    if "Price_in_Lakhs" in df.columns:
        df["price"] = df["Price_in_Lakhs"] * 100000
    if "City" in df.columns:
        df["city"] = df["City"]
    if "Property_Type" in df.columns:
        df["property_type"] = df["Property_Type"]
    if "Year_Built" in df.columns:
        df["year_listed"] = df["Year_Built"]
    if "Size_in_SqFt" in df.columns:
        df["area_sqft"] = df["Size_in_SqFt"]
        
    # Ensure fallback columns exist to prevent errors
    if "price" not in df.columns: df["price"] = 0
    if "city" not in df.columns: df["city"] = "Unknown"
    if "property_type" not in df.columns: df["property_type"] = "Unknown"
    if "year_listed" not in df.columns: df["year_listed"] = 2024
    if "area_sqft" not in df.columns: df["area_sqft"] = 0
        
    return df

df = load_data()

# ==========================================
# SIDEBAR FILTERS
# ==========================================
st.sidebar.header("Dashboard Filters")
selected_city = st.sidebar.multiselect(
    "Select City",
    options=df["city"].unique(),
    default=df["city"].unique()
)

selected_type = st.sidebar.multiselect(
    "Select Property Type",
    options=df["property_type"].unique(),
    default=df["property_type"].unique()
)

# Filter Data based on sidebar
filtered_df = df[(df["city"].isin(selected_city)) & (df["property_type"].isin(selected_type))]

# ==========================================
# MAIN DASHBOARD HEADER & METRICS
# ==========================================
st.title("🏠 Real Estate Market Analysis")
st.markdown("An interactive dashboard to explore property prices, trends, and features.")
st.divider()

# Calculate Summary Metrics
total_properties = len(filtered_df)
avg_price = int(np.mean(filtered_df["price"])) if total_properties > 0 else 0

# Find most expensive and affordable cities from the filtered dataset
if total_properties > 0:
    city_avg_prices = filtered_df.groupby("city")["price"].mean().sort_values(ascending=False)
    most_exp_city = city_avg_prices.index[0]
    most_aff_city = city_avg_prices.index[-1]
else:
    most_exp_city = "N/A"
    most_aff_city = "N/A"

# Display Metrics using Streamlit Columns
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Properties", f"{total_properties:,}")
col2.metric("Average Price (₹)", f"₹{avg_price:,.0f}")
col3.metric("Most Expensive City", most_exp_city)
col4.metric("Most Affordable City", most_aff_city)

st.divider()

# ==========================================
# CHARTS & VISUALIZATIONS
# ==========================================

row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("Price Distribution")
    if total_properties > 0:
        fig_price, ax_price = plt.subplots(figsize=(8, 4))
        sns.histplot(filtered_df["price"], bins=20, kde=True, color="skyblue", ax=ax_price)
        ax_price.set_xlabel("Price")
        ax_price.set_ylabel("Count")
        st.pyplot(fig_price)

with row1_col2:
    st.subheader("Average Price by Property Type")
    if total_properties > 0:
        type_price = filtered_df.groupby("property_type")["price"].mean().reset_index()
        fig_type, ax_type = plt.subplots(figsize=(8, 4))
        sns.barplot(data=type_price, x="property_type", y="price", palette="viridis", ax=ax_type)
        ax_type.set_xlabel("Property Type")
        ax_type.set_ylabel("Average Price")
        plt.xticks(rotation=45)
        st.pyplot(fig_type)

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.subheader("Furnished Status Distribution")
    if "Furnished_Status" in filtered_df.columns and not filtered_df.empty:
        counts = filtered_df['Furnished_Status'].value_counts()
        fig_furnish, ax_furnish = plt.subplots(figsize=(6, 6))
        ax_furnish.pie(counts, labels=counts.index, autopct='%1.1f%%', startangle=90, colors=sns.color_palette("pastel"))
        st.pyplot(fig_furnish)
    else:
        st.info("Furnished_Status data not available.")

with row2_col2:
    st.subheader("Top Amenities")
    if "Amenities" in filtered_df.columns and not filtered_df.empty:
        # Explode the comma-separated amenities string to count individual amenities
        amenities_split = filtered_df['Amenities'].dropna().str.split(', ')
        all_amenities = amenities_split.explode()
        amenity_counts = all_amenities.value_counts().head(10) # Top 10

        fig_amenities, ax_amenities = plt.subplots(figsize=(8, 5))
        amenity_counts.plot(kind='bar', color='seagreen', ax=ax_amenities)
        ax_amenities.set_ylabel("Count")
        plt.xticks(rotation=45, ha='right')
        st.pyplot(fig_amenities)
    else:
        st.info("Amenities data not available.")

st.divider()

# ==========================================
# ADVANCED ANALYTICS (CORRELATION & REGRESSION)
# ==========================================
st.header("Advanced Analytics")
row3_col1, row3_col2 = st.columns(2)

with row3_col1:
    st.subheader("Correlation Heatmap")
    # Select only numeric columns for correlation
    numeric_cols = filtered_df.select_dtypes(include=[np.number]).columns.tolist()
    if len(numeric_cols) > 1:
        corr = filtered_df[numeric_cols].corr()
        fig_corr, ax_corr = plt.subplots(figsize=(8, 6))
        sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', center=0, square=True, linewidths=0.5, ax=ax_corr)
        st.pyplot(fig_corr)
    else:
        st.warning("Not enough numeric data to generate correlation heatmap.")

with row3_col2:
    st.subheader("Size vs. Price Regression")
    if filtered_df["area_sqft"].std() > 0 and filtered_df["price"].std() > 0:
        fig_reg, ax_reg = plt.subplots(figsize=(8, 6))
        sns.regplot(data=filtered_df, x="area_sqft", y="price", scatter_kws={'alpha':0.5}, line_kws={'color':'red'}, ax=ax_reg)
        ax_reg.set_xlabel("Size (SqFt)")
        ax_reg.set_ylabel("Price")
        st.pyplot(fig_reg)
        
        # Calculate Correlation Coefficient
        corr_matrix = np.corrcoef(filtered_df["area_sqft"].values, filtered_df["price"].values)
        st.caption(f"**Correlation Coefficient (r):** {corr_matrix[0, 1]:.2f}")
    else:
        st.warning("Not enough variation in size or price to plot regression.")