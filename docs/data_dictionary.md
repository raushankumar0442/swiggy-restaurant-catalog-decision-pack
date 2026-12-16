Swiggy Capstone – Data Dictionary

Column| Data Type| Description| Business Use
restaurant_id| Integer| Unique restaurant identifier| Restaurant counting
restaurant_name| String| Name of the restaurant| Restaurant identification
city| String| Standardized Tier-1 city| City-wise analysis
cuisine| String| Standardized cuisine category| Cuisine performance
price_for_two| Integer| Approximate meal cost for two in INR| Price segmentation
rating| Float| Restaurant customer rating| Quality analysis
rating_count| Integer| Number of customer ratings| Customer feedback volume
monthly_orders| Integer| Monthly orders for the restaurant| Demand measurement
is_chain| Integer| 1 = Chain, 0 = Independent| Chain comparison
price_tier| String| Budget, Mid, Premium or Luxe| Price-tier analysis

Dataset Scope

- Source: Swiggy synthetic restaurant catalog dataset.
- Analysis scope: 8 Tier-1 cities.
- Cuisine categories: 12.
- Cleaned records: 1,257.
- North Star KPI: Total Monthly Orders.
