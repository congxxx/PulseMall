WITH trade AS (
    SELECT
        sku_id,
        category,
        brand,
        ROUND(SUM(pay_amount), 2) AS gmv,
        COUNT(DISTINCT order_id) AS paid_orders,
        SUM(quantity) AS item_quantity,
        COUNT(DISTINCT user_id) AS buyers
    FROM dwd_orders
    GROUP BY sku_id, category, brand
),
traffic AS (
    SELECT
        sku_id,
        category,
        brand,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) AS view_count,
        SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) AS cart_count,
        COUNT(DISTINCT user_id) AS visitors
    FROM dwd_events
    GROUP BY sku_id, category, brand
),
joined AS (
    SELECT
        COALESCE(t.sku_id, f.sku_id) AS sku_id,
        COALESCE(t.category, f.category) AS category,
        COALESCE(t.brand, f.brand) AS brand,
        COALESCE(t.gmv, 0.0) AS gmv,
        COALESCE(t.paid_orders, 0) AS paid_orders,
        COALESCE(t.item_quantity, 0) AS item_quantity,
        COALESCE(t.buyers, 0) AS buyers,
        COALESCE(f.view_count, 0) AS view_count,
        COALESCE(f.cart_count, 0) AS cart_count,
        COALESCE(f.visitors, 0) AS visitors
    FROM trade t
    FULL OUTER JOIN traffic f
        ON t.sku_id = f.sku_id
)
SELECT
    ROW_NUMBER() OVER (ORDER BY gmv DESC, view_count DESC, sku_id ASC) AS rank_no,
    sku_id,
    category,
    brand,
    gmv,
    paid_orders,
    item_quantity,
    buyers,
    view_count,
    cart_count,
    visitors
FROM joined
ORDER BY rank_no
LIMIT 10
