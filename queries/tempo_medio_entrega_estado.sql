SELECT
    customer_state,
    ROUND(AVG(delivery_time_days)) AS average_delivery_time_days
FROM fact_sales
WHERE delivery_date IS NOT NULL
GROUP BY customer_state
ORDER BY customer_state;