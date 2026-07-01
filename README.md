# FoodHub Order Analysis Dashboard

Interactive exploratory data analysis of 1,898 food delivery orders from FoodHub, 
built with Python, pandas, and Streamlit. Covers cuisine demand patterns, restaurant 
performance, delivery timing, and actionable business recommendations.

## Live Demo

[▶ Open Interactive Dashboard]https://foodapp-analysis-tdwqeyrkhn4tckzdmkrzmw.streamlit.app

## Business Problem

FoodHub is a food aggregator app that connects customers with restaurants. 
The company wanted to understand ordering patterns, evaluate operational performance, 
pinpoint top-earning restaurants, and identify growth opportunities across its platform.

## Key Findings

- **American cuisine dominates** — 584 orders total, 415 on weekends alone
- **Shake Shack leads revenue** — highest FoodHub commission among all restaurants  
- **71% of orders occur on weekends** — platform activity is heavily leisure-driven
- **38.8% of orders have no rating** — a significant blind spot in quality monitoring
- **Total FoodHub commission revenue: $6,166.30** across 1,898 orders
- **Avg delivery time: 24.2 min | Avg prep time: 27.4 min** — consistent and stable

## Dashboard Features

Four interactive tabs, all filtered in real time by day of week, cuisine type, and order cost:

| Tab | Content |
|-----|---------|
| Overview | Key metrics, cuisine demand chart, weekday vs weekend comparison |
| Restaurants | Top 10 by orders, top 10 by revenue, full performance table |
| Delivery & Timing | Time distributions, prep vs delivery scatter, weekday/weekend box plot |
| Conclusions & Recommendations | Full written analysis with 5 actionable business recommendations |

## Running Locally

```bash
git clone https://github.com/xmashaxxx/foodhub-analysis.git
cd foodhub-analysis
pip install -r requirements.txt
streamlit run app.py
```

The dataset (`foodhub_order.csv`) is included in this repository for demo purposes.

## Dataset

See [`data/README.md`](data/README.md) for the full column structure and statistics.
The data was provided as part of MIT IDSS coursework.

## Skills Demonstrated

`Python` `pandas` `numpy` `plotly` `Streamlit` `EDA` `Data Visualization` `Business Analysis`
