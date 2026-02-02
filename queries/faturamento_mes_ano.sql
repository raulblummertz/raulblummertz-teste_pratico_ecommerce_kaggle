SELECT 
    purchase_year AS order_purchase_year,
    purchase_month AS order_purchase_month,
    SUM(f.total_payment) AS total_payment
FROM fact_sales f
GROUP BY purchase_year, purchase_month
ORDER BY purchase_year, purchase_month
