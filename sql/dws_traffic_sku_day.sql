SELECT
    dt,
    sku_id,
    category,
    brand,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) AS view_count,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) AS cart_count,
    SUM(CASE WHEN event_type = 'favorite' THEN 1 ELSE 0 END) AS favorite_count,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchase_event_count,
    COUNT(DISTINCT user_id) AS visitors
FROM dwd_events
GROUP BY dt, sku_id, category, brand
