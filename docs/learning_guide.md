# PulseMall 学习指南

## 1. 项目要解决什么问题

这个项目模拟一个电商平台的数据开发场景：每天会产生用户行为、订单、商品、用户维度数据。大数据开发同学需要把这些杂乱的原始数据清洗、建模、汇总，最后产出可以被业务方使用的指标。

当前最小闭环回答三个问题：

- 今天卖了多少钱，也就是 GMV。
- 有多少访问用户、下单用户，转化率是多少。
- 哪些商品和渠道表现最好。

## 2. 为什么这适合大数据开发实习

大数据开发实习岗位通常不会只考某一个组件，而是看你是否理解一条数据链路：

- 数据从哪里来。
- 原始数据如何落地。
- 明细层如何清洗和补维。
- 汇总层如何复用。
- 应用层如何服务业务指标。
- 任务如何运行、失败如何发现、数据质量如何保证。

这个项目的第一版不追求组件堆满，而是先把一条链路跑通。面试时你可以先讲清楚闭环，再讲后续如何扩展 Kafka、Flink、Airflow、ClickHouse。

## 3. Docker 组件说明

当前 Docker Compose 中有三类任务服务，都使用 Docker 官方 `spark:3.5.8-python3` 镜像：

| 服务 | 作用 |
|------|------|
| `data-seed` | Python 任务，生成模拟 CSV 数据 |
| `spark-etl` | Spark local 模式任务，执行数仓 ETL |
| `quality-check` | Spark local 模式任务，执行数据质量检查 |

为什么这样设计：

- Spark 用 Docker 部署，避免本机 Java、Spark、Python 依赖混乱。
- 第一版使用 Spark local 模式，资源消耗更低，镜像依赖更少，更适合个人电脑跑通闭环。
- Python 产数也放进 Spark Python 镜像里，减少额外镜像拉取。
- ETL 和质量检查拆成两个任务，接近真实生产里的任务拆分。

## 4. 数据流

```mermaid
flowchart TD
    A["generate_data.py"] --> B["data/raw/*.csv"]
    B --> C["ODS 原始贴源层"]
    C --> D["DWD 清洗明细层"]
    D --> E["DWS 主题汇总层"]
    E --> F["ADS 应用指标层"]
    F --> G["reports CSV"]
    F --> H["data_quality.md"]
```

## 5. 数仓分层怎么理解

### ODS：原始贴源层

位置：`warehouse/ods/`

ODS 尽量保留原始数据形态，只做类型标准化。例如把 CSV 里的时间字符串转成 timestamp/date。它的价值是可追溯，后续发现问题时可以回到贴源层排查。

### DWD：明细事实层

位置：`warehouse/dwd/`

DWD 开始做清洗和补维：

- 订单只保留 `paid` 状态。
- 过滤数量和金额异常的数据。
- 行为表只保留合法事件类型。
- 把城市、性别、年龄段、品类、品牌等维度字段补到明细表。

面试表达：DWD 负责沉淀干净、可复用的业务明细事实。

### DWS：主题汇总层

位置：`warehouse/dws/`

DWS 围绕主题汇总：

- `dws_trade_user_day`：用户粒度的每日交易汇总。
- `dws_traffic_sku_day`：商品粒度的每日流量汇总。

面试表达：DWS 降低 ADS 重复计算成本，让多个报表共享同一批中间汇总。

### ADS：应用指标层

位置：`warehouse/ads/`

ADS 直接面向业务查询：

- `ads_daily_overview`：每日大盘。
- `ads_top_skus`：商品销售榜。
- `ads_channel_funnel`：渠道漏斗。

面试表达：ADS 关注指标口径稳定、查询方便、服务业务场景。

## 6. 推荐阅读代码顺序

1. `jobs/generate_data.py`
   - 看模拟数据有哪些实体：用户、商品、行为、订单。
   - 理解随机种子为什么能保证结果可复现。

2. `jobs/spark_etl.py`
   - 看 SparkSession 如何创建。
   - 看 schema 如何定义，为什么不用完全依赖自动推断。
   - 看 ODS、DWD、DWS、ADS 的写出路径。

3. `sql/*.sql`
   - 看 GMV、UV、转化率、TopN、渠道漏斗如何用 SQL 表达。

4. `jobs/quality_checks.py`
   - 看质量检查如何覆盖非空、日期、金额、转化率范围、报表导出。

## 7. 当前指标口径

| 指标 | 口径 |
|------|------|
| GMV | 已支付订单 `pay_amount` 之和 |
| paid_orders | 已支付订单去重数 |
| buyers | 已支付订单用户去重数 |
| visitors | 行为明细用户去重数 |
| view_count | `event_type = 'view'` 的行为数 |
| cart_count | `event_type = 'cart'` 的行为数 |
| conversion_rate | `buyers / visitors` |

更完整的数据字典见 [data_model.md](data_model.md)。

## 8. 面试时可以这样讲

可以按这个顺序讲：

1. 业务背景：模拟电商平台，需要建设离线数仓支撑 GMV、转化率、商品榜、渠道漏斗等指标。
2. 技术架构：Docker Compose 部署 Spark Python 任务容器，Python 生成数据，Spark SQL 进行分层建模。
3. 分层设计：ODS 保留贴源，DWD 清洗补维，DWS 按主题汇总，ADS 面向应用报表。
4. 工程保障：增加数据质量检查，检查非空、金额正值、日期、转化率范围和报表导出。
5. 可扩展方向：用 Kafka 接入实时行为流，用 Flink 做实时大盘，用 Airflow 编排任务，用 ClickHouse 承载 ADS 查询。

## 9. 下一步扩展建议

最推荐的后续路线：

1. 加 Airflow：把 `data-seed`、`spark-etl`、`quality-check` 编排成 DAG。
2. 加 Kafka：把用户行为改成流式生产。
3. 加 Flink：计算实时 UV、GMV、渠道漏斗。
4. 加 ClickHouse：把 ADS 指标写入 OLAP 引擎。
5. 加简历材料：项目描述、技术难点、优化点、面试追问。
