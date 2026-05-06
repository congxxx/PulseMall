SELECT
    dt,
    user_id,
    city,
    COUNT(DISTINCT order_id) AS paid_orders,
    SUM(quantity) AS item_quantity,
    ROUND(SUM(pay_amount), 2) AS gmv
FROM dwd_orders
GROUP BY dt, user_id, city
