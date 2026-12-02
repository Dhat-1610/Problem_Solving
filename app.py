import streamlit as st
import pandas as pd

st.set_page_config(page_title="Executive Sales Dashboard", layout="wide")

# 1. File Uploader
uploaded_file = st.sidebar.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Year"] = df["Order Date"].dt.year
    df["Month_Year"] = df["Order Date"].dt.to_period("M").astype(str)

    # 2. Power BI-Style Slicers (Sidebar Filters)
    st.sidebar.header("Slicers & Filters")

    years = sorted(df["Year"].dropna().unique())
    selected_years = st.sidebar.multiselect("Order Year", years, default=years)

    markets = sorted(df["Market"].dropna().unique())
    selected_markets = st.sidebar.multiselect("Market", markets, default=markets)

    categories = sorted(df["Category"].dropna().unique())
    selected_categories = st.sidebar.multiselect("Category", categories, default=categories)

    filtered_df = df[
        (df["Year"].isin(selected_years)) &
        (df["Market"].isin(selected_markets)) &
        (df["Category"].isin(selected_categories))
    ]

    # 3. Top KPI Cards Row (with Borders)
    total_sales = filtered_df["Sales"].sum()
    total_profit = filtered_df["Profit"].sum()
    profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
    total_orders = filtered_df["Order ID"].nunique()

    c1, c2, c3, c4 = st.columns(4)
    with c1.container(border=True):
        st.metric("Total Sales", f"${total_sales:,.0f}")
    with c2.container(border=True):
        st.metric("Total Profit", f"${total_profit:,.0f}")
    with c3.container(border=True):
        st.metric("Profit Margin", f"{profit_margin:.1f}%")
    with c4.container(border=True):
        st.metric("Total Orders", f"{total_orders:,}")

    # 4. Row 1: Category Share (Progress Bars) + Ship Mode Share
    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        with st.container(border=True):
            st.subheader("Sales Share by Category")
            cat_df = filtered_df.groupby("Category", as_index=False)["Sales"].sum()
            cat_df["Share (%)"] = (cat_df["Sales"] / total_sales * 100) if total_sales > 0 else 0
            st.dataframe(
                cat_df.sort_values("Sales", ascending=False),
                column_config={
                    "Sales": st.column_config.NumberColumn(format="$%,.0f"),
                    "Share (%)": st.column_config.ProgressColumn(
                        format="%.1f%%", min_value=0, max_value=100
                    ),
                },
                hide_index=True,
                use_container_width=True,
            )

    with row1_col2:
        with st.container(border=True):
            st.subheader("Orders Share by Ship Mode")
            ship_df = filtered_df.groupby("Ship Mode", as_index=False)["Order ID"].nunique()
            ship_df.columns = ["Ship Mode", "Orders"]
            ship_df["Share (%)"] = (ship_df["Orders"] / total_orders * 100) if total_orders > 0 else 0
            st.dataframe(
                ship_df.sort_values("Orders", ascending=False),
                column_config={
                    "Share (%)": st.column_config.ProgressColumn(
                        format="%.1f%%", min_value=0, max_value=100
                    ),
                },
                hide_index=True,
                use_container_width=True,
            )

    # 5. Row 2: Horizontal Bar Chart (Sub-Category) + Area Chart (Segment Trend)
    row2_col1, row2_col2 = st.columns(2)

    with row2_col1:
        with st.container(border=True):
            st.subheader("Sales & Profit by Sub-Category")
            subcat_df = (
                filtered_df.groupby("Sub-Category")[["Sales", "Profit"]]
                .sum()
                .sort_values("Sales", ascending=True)
            )
            st.bar_chart(subcat_df, horizontal=True)

    with row2_col2:
        with st.container(border=True):
            st.subheader("Sales by Customer Segment Over Time")
            seg_trend = (
                filtered_df.pivot_table(
                    index="Month_Year", columns="Segment", values="Sales", aggfunc="sum"
                )
                .fillna(0)
            )
            st.area_chart(seg_trend)

    # 6. Row 3: Multi-Line Trend + Discount vs. Profit Scatter Plot
    row3_col1, row3_col2 = st.columns(2)

    with row3_col1:
        with st.container(border=True):
            st.subheader("Monthly Sales vs. Profit Trend")
            trend_df = (
                filtered_df.groupby("Month_Year")[["Sales", "Profit"]]
                .sum()
                .sort_index()
            )
            st.line_chart(trend_df)

    with row3_col2:
        with st.container(border=True):
            st.subheader("Sales vs. Profit (Colored by Category)")
            st.scatter_chart(
                filtered_df,
                x="Sales",
                y="Profit",
                color="Category",
                size="Quantity",
            )

    # 7. Row 4: Top 10 Products & Top 10 Countries
    row4_col1, row4_col2 = st.columns(2)

    with row4_col1:
        with st.container(border=True):
            st.subheader("Top 10 Products by Sales")
            top_products = (
                filtered_df.groupby("Product Name")["Sales"]
                .sum()
                .nlargest(10)
            )
            st.bar_chart(top_products, horizontal=True)

    with row4_col2:
        with st.container(border=True):
            st.subheader("Top 10 Countries by Sales")
            top_countries = (
                filtered_df.groupby("Country")["Sales"]
                .sum()
                .nlargest(10)
            )
            st.bar_chart(top_countries, horizontal=True)

    # 8. Raw Data Expander
    with st.expander("View Detailed Order Records"):
        st.dataframe(filtered_df, use_container_width=True)

else:
    st.info("Upload your CSV file from the sidebar to generate the dashboard.")
