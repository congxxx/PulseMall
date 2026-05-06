# PulseMall 实时电商数据仓库与指标服务平台

这是一个面向大数据开发实习求职的最小可运行闭环项目。当前版本先完成离线数仓闭环：

1. 使用 Python 生成模拟电商数据。
2. 使用 Docker Compose 启动官方 Spark Python 容器。
3. 使用 Spark 读取原始 CSV，构建 ODS、DWD、DWS、ADS 分层。
4. 导出 ADS 指标报表。
5. 运行数据质量检查并生成质量报告。

后续可以在这个基础上继续加入 Kafka、Flink、Airflow、ClickHouse 等组件。

## 快速开始

前置条件：

- Docker Desktop 已安装并启动
- Docker Compose v2 可用
- 能拉取 Docker 官方镜像 `spark:3.5.8-python3`
- 建议内存 8GB 以上，16GB 更舒服

在 PowerShell 中运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1
```

运行成功后查看：

- `reports/ads_daily_overview/part-*.csv`：每日 GMV、订单数、UV、转化率
- `reports/ads_top_skus/part-*.csv`：GMV Top SKU
- `reports/ads_channel_funnel/part-*.csv`：渠道漏斗
- `reports/data_quality.md`：数据质量报告
- `warehouse/`：Spark 生成的 Parquet 数仓分层数据

也可以运行验收脚本一次性检查输出：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\validate_outputs.ps1
```

## 手动分步运行

如果想观察每一步，可以手动执行：

```powershell
docker compose run --rm data-seed
docker compose run --rm spark-etl
docker compose run --rm quality-check
docker compose down
```

## 项目结构

```text
.
├── docker-compose.yml          # Docker 化运行环境
├── jobs/
│   ├── generate_data.py        # 生成模拟原始数据
│   ├── spark_etl.py            # Spark 数仓分层 ETL
│   └── quality_checks.py       # 数据质量检查
├── sql/
│   ├── dws_trade_user_day.sql
│   ├── dws_traffic_sku_day.sql
│   ├── ads_daily_overview.sql
│   ├── ads_top_skus.sql
│   └── ads_channel_funnel.sql
├── docs/
│   ├── learning_guide.md       # 学习指南
│   ├── data_model.md           # 数据模型和指标口径
│   └── runbook.md              # 运行与排错手册
├── scripts/
│   ├── run_pipeline.ps1        # 一键运行脚本
│   ├── generate_data_local.ps1 # Docker 不可用时的本地数据生成脚本
│   └── validate_outputs.ps1    # pipeline 输出验收脚本
├── data/raw/                   # 生成的原始 CSV
├── warehouse/                  # ODS/DWD/DWS/ADS Parquet
└── reports/                    # 可读报表和质量报告
```

## 当前最小闭环

```mermaid
flowchart LR
    A["Python data generator"] --> B["data/raw CSV"]
    B --> C["Spark local-mode ODS parquet"]
    C --> D["Spark DWD clean detail"]
    D --> E["Spark SQL DWS summary"]
    E --> F["Spark SQL ADS metrics"]
    F --> G["reports CSV"]
    F --> H["quality checks"]
```

## 你应该重点学习什么

- 为什么数仓要分 ODS、DWD、DWS、ADS。
- DWD 明细层如何清洗异常数据、补充维度字段。
- DWS 汇总层如何围绕业务主题沉淀复用指标。
- ADS 应用层如何面向报表、看板和业务查询。
- Spark SQL 如何表达 GMV、UV、转化率、TopN、渠道漏斗。
- 数据质量检查如何让项目更像真实生产工程。

## 镜像拉取说明

本项目默认使用 Docker 官方镜像：

```text
spark:3.5.8-python3
```

如果你的 Docker 镜像源访问 Docker Hub 不稳定，可以手动指定其他可用的 Spark Python 镜像：

```powershell
$env:SPARK_IMAGE="spark:3.5.8-python3"
powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1
```

如果只是想先学习原始数据结构，可以不等 Docker 镜像，先用本机 Python 生成数据：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\generate_data_local.ps1
```

详细学习路径见 [docs/learning_guide.md](docs/learning_guide.md)。
