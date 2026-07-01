import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="FoodHub Dashboard", page_icon="🍔", layout="wide")

# ── helpers ───────────────────────────────────────────────────────────────────

def load_data(file) -> pd.DataFrame:
    df = pd.read_csv(file)
    df["rating"] = df["rating"].replace("Not given", np.nan)
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["revenue"] = df["cost_of_the_order"].apply(
        lambda x: x * 0.25 if x > 20 else (x * 0.15 if x > 5 else 0)
    )
    df["total_delivery_time"] = df["food_preparation_time"] + df["delivery_time"]
    return df


def apply_filters(df, day_filter, cuisines, cost_range):
    if day_filter == "Weekday":
        df = df[df["day_of_the_week"] == "Weekday"]
    elif day_filter == "Weekend":
        df = df[df["day_of_the_week"] == "Weekend"]
    df = df[df["cuisine_type"].isin(cuisines)]
    df = df[df["cost_of_the_order"].between(cost_range[0], cost_range[1])]
    return df


# ── sidebar ───────────────────────────────────────────────────────────────────

st.sidebar.title("🍔 FoodHub")
uploaded = st.sidebar.file_uploader("Upload foodhub_order.csv", type="csv")

uploaded = st.sidebar.file_uploader("Upload your own CSV (optional)", type="csv")

if uploaded is not None:
    df_raw = load_data(uploaded)
else:
    import os
    default_path = os.path.join(os.path.dirname(__file__), "foodhub_order.csv")
    if os.path.exists(default_path):
        df_raw = load_data(default_path)
    else:
        st.title("FoodHub Order Analysis Dashboard")
        st.info("Upload `foodhub_order.csv` using the sidebar to explore the data.")
        st.stop()

st.sidebar.markdown("---")
st.sidebar.subheader("Filters")
day_filter = st.sidebar.radio("Day of week", ["All", "Weekday", "Weekend"])
all_cuisines = sorted(df_raw["cuisine_type"].dropna().unique().tolist())
cuisines = st.sidebar.multiselect("Cuisine type", all_cuisines, default=all_cuisines)
cost_max = float(df_raw["cost_of_the_order"].max())
cost_range = st.sidebar.slider("Order cost ($)", 0.0, cost_max, (0.0, cost_max), step=0.5)

if not cuisines:
    st.warning("No cuisines selected — select at least one in the sidebar.")
    st.stop()

df = apply_filters(df_raw, day_filter, cuisines, cost_range)

if df.empty:
    st.warning("No orders match the current filters.")
    st.stop()

# ── tabs ──────────────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4 = st.tabs(
    ["Overview", "Restaurants", "Delivery & Timing", "Conclusions & Recommendations"]
)

# ─── TAB 1 — OVERVIEW ────────────────────────────────────────────────────────
with tab1:
    st.header("Overview")

    pct_rated = (df["rating"].notna().sum() / len(df)) * 100
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Orders", f"{len(df):,}")
    c2.metric("Avg Order Cost", f"${df['cost_of_the_order'].mean():.2f}")
    c3.metric("Avg Delivery Time", f"{df['delivery_time'].mean():.1f} min")
    c4.metric("Avg Food Prep Time", f"{df['food_preparation_time'].mean():.1f} min")
    c5.metric("Orders Rated", f"{pct_rated:.1f}%")

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Cuisine Demand")
        cuisine_counts = df["cuisine_type"].value_counts().reset_index()
        cuisine_counts.columns = ["Cuisine", "Orders"]
        fig = px.bar(
            cuisine_counts, x="Orders", y="Cuisine", orientation="h",
            color="Orders", color_continuous_scale="Blues",
            title="Orders by Cuisine Type",
        )
        fig.update_layout(coloraxis_showscale=False, yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.subheader("Weekday vs Weekend")
        day_counts = df["day_of_the_week"].value_counts().reset_index()
        day_counts.columns = ["Day Type", "Orders"]
        fig = px.bar(
            day_counts, x="Day Type", y="Orders", color="Day Type",
            color_discrete_map={"Weekday": "#4C8EDA", "Weekend": "#1F5FAD"},
            title="Order Count: Weekday vs Weekend", text="Orders",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

# ─── TAB 2 — RESTAURANTS ─────────────────────────────────────────────────────
with tab2:
    st.header("Restaurant Performance")
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Top 10 by Order Count")
        top_count = df["restaurant_name"].value_counts().head(10).reset_index()
        top_count.columns = ["Restaurant", "Orders"]
        fig = px.bar(
            top_count, x="Orders", y="Restaurant", orientation="h",
            color="Orders", color_continuous_scale="Blues",
            title="Top 10 Restaurants by Orders",
        )
        fig.update_layout(coloraxis_showscale=False, yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.subheader("Top 10 by Revenue (FoodHub Commission)")
        top_rev = (
            df.groupby("restaurant_name")["revenue"]
            .sum().sort_values(ascending=False).head(10).reset_index()
        )
        top_rev.columns = ["Restaurant", "Commission ($)"]
        fig = px.bar(
            top_rev, x="Commission ($)", y="Restaurant", orientation="h",
            color="Commission ($)", color_continuous_scale="Blues",
            title="Top 10 Restaurants by Commission Earned",
        )
        fig.update_layout(coloraxis_showscale=False, yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Restaurant Performance Table")
    perf = (
        df.groupby("restaurant_name")
        .agg(Orders=("order_id", "count"), Avg_Cost=("cost_of_the_order", "mean"),
             Avg_Rating=("rating", "mean"), Total_Revenue=("revenue", "sum"))
        .reset_index().rename(columns={"restaurant_name": "Restaurant"})
        .sort_values("Orders", ascending=False)
    )
    perf["Avg_Cost"] = perf["Avg_Cost"].round(2)
    perf["Avg_Rating"] = perf["Avg_Rating"].round(2)
    perf["Total_Revenue"] = perf["Total_Revenue"].round(2)
    perf.columns = ["Restaurant", "Orders", "Avg Cost ($)", "Avg Rating", "Commission ($)"]
    st.dataframe(perf, use_container_width=True, height=400)

# ─── TAB 3 — DELIVERY & TIMING ───────────────────────────────────────────────
with tab3:
    st.header("Delivery & Timing")
    col_a, col_b = st.columns(2)

    with col_a:
        fig = px.histogram(df, x="delivery_time", nbins=20,
            color_discrete_sequence=["#4C8EDA"],
            title="Distribution of Delivery Times",
            labels={"delivery_time": "Delivery Time (min)"})
        fig.update_layout(bargap=0.05)
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        fig = px.histogram(df, x="food_preparation_time", nbins=16,
            color_discrete_sequence=["#1F5FAD"],
            title="Distribution of Food Preparation Times",
            labels={"food_preparation_time": "Prep Time (min)"})
        fig.update_layout(bargap=0.05)
        st.plotly_chart(fig, use_container_width=True)

    fig = px.scatter(df, x="food_preparation_time", y="delivery_time",
        color="cuisine_type", opacity=0.7,
        title="Food Prep Time vs Delivery Time by Cuisine",
        labels={"food_preparation_time": "Food Prep Time (min)",
                "delivery_time": "Delivery Time (min)", "cuisine_type": "Cuisine"})
    st.plotly_chart(fig, use_container_width=True)

    fig = px.box(df, x="day_of_the_week", y="delivery_time", color="day_of_the_week",
        color_discrete_map={"Weekday": "#4C8EDA", "Weekend": "#1F5FAD"},
        title="Delivery Time Distribution by Day Type",
        labels={"day_of_the_week": "Day Type", "delivery_time": "Delivery Time (min)"})
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# ─── TAB 4 — CONCLUSIONS & RECOMMENDATIONS ───────────────────────────────────
with tab4:
    st.header("Conclusions & Recommendations")
    st.caption("Based on the full exploratory data analysis of 1,898 FoodHub orders.")

    st.info("**Headline numbers:** Total FoodHub commission revenue: **$6,166.30** · "
            "Orders rated: **61.2%** · Unrated: **38.8%** · Weekend orders: **71%** of total")

    st.subheader("Key Observations")
    st.markdown("""
- **Customer demand is concentrated in a few cuisines.** American cuisine dominates (584 orders; 415 on weekends). Japanese and Italian follow. Korean, Vietnamese, Southern, and French have very low order counts.
- **Order costs are low to mid-range.** Most orders fall between $10–17. Only 29% exceed $20. The distribution is right-skewed — large orders are relatively rare.
- **Operational performance is consistent.** Food preparation time ranges 20–35 minutes (avg 27 min). Delivery time ranges 15–33 minutes (avg 25 min). Both distributions are tight with no extreme outliers.
- **Customer satisfaction is high — but incomplete.** Ratings are overwhelmingly 5 stars, then 4, then 3. No negative ratings exist. 736 orders (38.8%) have no rating, limiting reliability.
- **Weekends drive the majority of business.** 71% of orders occur on weekends, aligning with leisure behavior and reduced weekday cooking.
    """)

    st.subheader("Conclusions")
    st.markdown("""
FoodHub's overall performance shows strong and stable demand, but that demand is unevenly distributed across cuisines and restaurants. Customer preferences are highly concentrated in American, Japanese, and Italian cuisines, while several other categories receive very little traffic. Operational metrics such as preparation and delivery times are consistent and reliable, suggesting that logistics are not a major barrier to customer satisfaction.

However, the platform's ability to evaluate customer experience is limited by the **38.8% of orders with no rating**, which creates blind spots in quality monitoring. Weekend orders dominate the platform's activity, indicating that FoodHub's revenue is heavily tied to leisure-driven behavior.
    """)

    st.subheader("Recommendations")

    st.markdown("**1. Strengthen partnerships with top-performing cuisines**")
    st.markdown("Since American, Japanese, and Italian cuisines dominate demand, offer promotions and bundle packages to drive more sales. Negotiate volume-based commission incentives with high-revenue restaurants — lower commission rates once they exceed a sales threshold drives revenue on both sides.")

    st.markdown("**2. Develop targeted growth strategies for underrepresented cuisines**")
    st.markdown("Korean, Vietnamese, Southern, and French cuisines receive very little traffic. Promote these with campaigns like *'Try Something New Tonight'* or cuisine-specific deals during slow weekdays. This diversifies the platform and helps lower-revenue restaurants grow.")

    st.markdown("**3. Improve the rating capture process**")
    st.markdown("With nearly 40% of orders unrated, FoodHub is missing critical satisfaction data. Add push notifications after delivery to prompt ratings; offer small incentives (loyalty points, next-order discounts) for consistent rating behavior.")

    st.markdown("**4. Lean into upselling to grow average order value**")
    st.markdown("Only 29% of orders exceed $20. Offer bundle deals (entrée + drink + dessert), add upsell prompts (*'Add a side for $3?'*), and family-size bundles. These changes can meaningfully increase commission revenue.")

    st.markdown("**5. Standardize operational expectations and support lagging restaurants**")
    st.markdown("Across top-earning restaurants, average cost per order is tightly clustered between $16–17 and prep times between 26–28 minutes. Share these benchmarks with underperforming restaurants as targets to work toward, and offer operational support to help them meet platform standards.")