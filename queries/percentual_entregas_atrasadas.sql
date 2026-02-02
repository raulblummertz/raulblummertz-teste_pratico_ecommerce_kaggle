SELECT 
    ROUND(
        SUM(CASE WHEN f.is_delayed = TRUE THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    ) AS percentual_atraso
FROM fact_sales f
WHERE f.delivery_date IS NOT NULL;