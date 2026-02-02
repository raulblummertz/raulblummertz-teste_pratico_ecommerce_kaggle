SELECT 
    p.product_category_name,
    COUNT(DISTINCT f.order_id) as total_orders,
    SUM(f.total_payment) as total_revenue
FROM fact_sales f
JOIN dim_products p ON f.product_id = p.product_id
WHERE f.order_status NOT IN ('canceled', 'unavailable')
GROUP BY p.product_category_name
ORDER BY total_revenue DESC
LIMIT 10;