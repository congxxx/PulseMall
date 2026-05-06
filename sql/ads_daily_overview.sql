WITH trade AS (
    SELECT
        dt,
        ROUND(SUM(pay_amount), 2) AS gmv,
        COUNT(DISTINCT order_id) AS paid_orders,
        COUNT(DISTINCT user_id) AS buyers,
        SUM(quantity) AS item_quantity
    FROM dwd_orders
    GROUP BY dt
),
traffic AS (
    SELECT
        dt,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) AS view_count,
        SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) AS cart_count,
        SUM(CASE WHEN event_type = 'favorite' THEN 1 ELSE 0 END) AS favorite_count,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchase_event_count,
        COUNT(DISTINCT user_id) AS visitors
    FROM dwd_events
    GROUP BY dt
)
SELECT
    COALESCE(t.dt, f.dt) AS dt,
    COALESCE(t.gmv, 0.0) AS gmv,
    COALESCE(t.paid_orders, 0) AS paid_orders,
    COALESCE(t.buyers, 0) AS buyers,
    COALESCE(t.item_quantity, 0) AS item_quantity,
    COALESCE(f.view_count, 0) AS view_count,
    COALESCE(f.cart_count, 0) AS cart_count,
    COALESCE(f.favorite_count, 0) AS favorite_count,
    COALESCE(f.purchase_event_count, 0) AS purchase_event_count,
    COALESCE(f.visitors, 0) AS visitors,
    CASE
        WHEN COALESCE(f.visitors, 0) > 0
            THEN ROUND(CAST(COALESCE(t.buyers, 0) AS DOUBLE) / COALESCE(f.visitors, 0), 4)
        ELSE 0.0
    END AS conversion_rate
FROM trade t
FULL OUTER JOIN traffic f
    ON t.dt = f.dt
ORDER BY dt
