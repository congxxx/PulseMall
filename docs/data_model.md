# 数据模型与指标口径

## 原始数据

### users.csv

| 字段 | 含义 |
|------|------|
| user_id | 用户 ID |
| register_date | 注册日期 |
| city | 城市 |
| gender | 性别 |
| age_band | 年龄段 |

### products.csv

| 字段 | 含义 |
|------|------|
| sku_id | 商品 ID |
| category | 商品品类 |
| brand | 品牌 |
| price | 标准价格 |

### events.csv

| 字段 | 含义 |
|------|------|
| event_id | 行为 ID |
| user_id | 用户 ID |
| sku_id | 商品 ID |
| event_type | 行为类型：view、cart、favorite、purchase |
| event_ts | 行为时间 |
| session_id | 会话 ID |
| channel | 渠道 |

### orders.csv

| 字段 | 含义 |
|------|------|
| order_id | 订单 ID |
| user_id | 用户 ID |
| sku_id | 商品 ID |
| order_ts | 下单时间 |
| quantity | 购买数量 |
| pay_amount | 支付金额 |
| status | 订单状态：paid、refunded、canceled |

## 数仓表

### ODS

| 表 | 说明 |
|------|------|
| ods_users | 用户原始表，完成日期类型转换 |
| ods_products | 商品原始表 |
| ods_events | 行为原始表，补充 `dt` 分区日期字段 |
| ods_orders | 订单原始表，补充 `dt` 分区日期字段 |

### DWD

| 表 | 粒度 | 说明 |
|------|------|------|
| dwd_events | 一条用户行为 | 过滤非法事件，关联用户和商品维度 |
| dwd_orders | 一条已支付订单 | 只保留 paid 订单，过滤金额和数量异常，关联用户和商品维度 |

### DWS

| 表 | 粒度 | 说明 |
|------|------|------|
| dws_trade_user_day | 日期 + 用户 | 每个用户每天的订单数、商品件数、GMV |
| dws_traffic_sku_day | 日期 + 商品 | 每个商品每天的浏览、加购、收藏、购买行为、访客数 |

### ADS

| 表 | 用途 |
|------|------|
| ads_daily_overview | 每日经营大盘 |
| ads_top_skus | 商品销售排行榜 |
| ads_channel_funnel | 渠道转化漏斗 |

## 指标口径

| 指标 | SQL 口径 |
|------|------|
| GMV | `SUM(pay_amount)`，只统计 paid 订单 |
| paid_orders | `COUNT(DISTINCT order_id)`，只统计 paid 订单 |
| buyers | `COUNT(DISTINCT user_id)`，只统计 paid 订单用户 |
| item_quantity | `SUM(quantity)`，只统计 paid 订单 |
| view_count | `SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END)` |
| cart_count | `SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END)` |
| favorite_count | `SUM(CASE WHEN event_type = 'favorite' THEN 1 ELSE 0 END)` |
| purchase_event_count | `SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)` |
| visitors | `COUNT(DISTINCT user_id)`，基于行为表 |
| conversion_rate | `buyers / visitors` |

## 口径注意点

- 订单支付和行为购买是两个不同事件。GMV 以订单表为准，行为购买用于分析漏斗。
- 当前项目没有真实用户登录、退款冲正、跨天支付等复杂情况，后续可以作为扩展点。
- `conversion_rate` 在每日大盘中使用支付用户数除以行为访客数，适合求职项目演示，但真实业务中需要进一步定义口径。
