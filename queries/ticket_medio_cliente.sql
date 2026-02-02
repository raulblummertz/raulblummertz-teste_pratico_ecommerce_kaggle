SELECT 
    f.customer_id,
    ROUND(AVG(f.total_payment), 2) AS ticket_medio
FROM fact_sales f
GROUP BY f.customer_id
ORDER BY ticket_medio DESC;