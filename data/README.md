# Dataset

**Name:** FoodHub Order Data  
**Source:** Provided as part of MIT IDSS coursework (not redistributable)  
**Size:** 1,898 rows × 9 columns

## Structure

| Column | Type | Description |
|--------|------|-------------|
| order_id | int | Unique order identifier |
| customer_id | int | Customer identifier |
| restaurant_name | object | Name of the restaurant |
| cuisine_type | object | Type of cuisine ordered |
| cost_of_the_order | float | Order cost in USD |
| day_of_the_week | object | Weekday or Weekend |
| rating | float | Customer rating (1-5, ~39% missing) |
| food_preparation_time | int | Minutes to prepare food |
| delivery_time | int | Minutes to deliver |

## Key Statistics
- 178 unique restaurants
- 14 cuisine types
- Average order cost: ~$16.50
- Average delivery time: ~24 minutes
- Total FoodHub commission revenue: $6,166.30
