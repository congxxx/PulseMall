SELECT
    dt,
    channel,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) AS view_count,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) AS cart_count,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchase_event_count,
    COUNT(DISTINCT user_id) AS visitors,
    CASE
        WHEN COUNT(DISTINCT user_id) > 0
            THEN ROUND(SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) / CAST(COUNT(DISTINCT user_id) AS DOUBLE), 4)
        ELSE 0.0
    END AS cart_rate,
    CASE
        WHEN COUNT(DISTINCT user_id) > 0
            THEN ROUND(SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) / CAST(COUNT(DISTINCT user_id) AS DOUBLE), 4)
        ELSE 0.0
    END AS purchase_rate
FROM dwd_events
GROUP BY dt, channel
ORDER BY dt, channel
