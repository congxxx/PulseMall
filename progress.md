# 进度日志

## 会话：2026-05-06

### 阶段 1：需求与岗位信号
- **状态：** complete
- **开始时间：** 2026-05-06 Asia/Shanghai
- 执行的操作：
  - 读取中文 planning-with-files 技能说明和模板。
  - 检查工作区，确认目前仅有 `.codex` 目录，没有已有项目文件。
  - 检索近期大数据开发/数据工程实习岗位要求。
  - 提炼出项目需要覆盖：SQL、Hive/Spark/Flink/Kafka、ETL、数仓建模、调度、数据质量、业务指标。
- 创建/修改的文件：
  - `task_plan.md`
  - `findings.md`
  - `progress.md`

### 阶段 2：项目范围与技术方案
- **状态：** complete
- 执行的操作：
  - 设定项目主题为“PulseMall 实时电商数据仓库与指标服务平台”。
  - 初步确定推荐技术栈和分阶段路线。
  - 根据用户要求裁剪为 Docker Compose + Spark + Parquet 的最小运行闭环。
- 创建/修改的文件：
  - `task_plan.md`
  - `findings.md`
  - `progress.md`

### 阶段 3：项目骨架与数据闭环
- **状态：** complete
- 执行的操作：
  - 创建 Docker Compose 运行环境，包含 Spark master/worker、数据生成、ETL、质量检查服务。
  - 创建 Python 模拟数据生成脚本。
  - 创建 Spark ETL 脚本，实现 ODS、DWD、DWS、ADS 分层。
  - 创建 Spark SQL 指标脚本，覆盖每日大盘、商品 TopN、渠道漏斗。
  - 创建数据质量检查脚本。
  - 创建 README、学习指南、数据模型文档、运行排错手册。
  - 运行 Python 语法校验，通过。
  - 运行 Docker Compose 配置校验，通过。
  - 本地运行数据生成脚本，通过，生成 users/products/events/orders 四张原始表。
  - 尝试连接 Docker daemon 运行完整容器闭环，因 Windows 权限被拒绝，提升权限审批超时，未能在当前会话完成 Spark 容器验证。
  - 用户在本机运行一键脚本，发现 `bitnami/spark:3.5.1` 镜像拉取失败，且原脚本没有在 Docker 命令失败时中止。
  - 将 `docker-compose.yml` 改为 Docker 官方镜像 `spark:3.5.8-python3`，Spark 任务改为 `local[*]` 模式。
  - 修复 `scripts/run_pipeline.ps1` 的失败处理，避免 Docker 步骤失败后继续执行并显示假成功。
  - 用户再次运行后，确认脚本已能正确中止；当前剩余问题是 Docker Desktop 通过 `docker.xuanyuan.me` 拉取官方 Spark 镜像仍被 429 限流。
  - 为 `scripts/run_pipeline.ps1` 增加镜像预检：先 `docker image inspect`，缺失时先 `docker pull`，失败后输出 registry mirror 修复步骤。
  - 新增 `scripts/generate_data_local.ps1`，在 Docker 镜像不可用时可先用本机 Python 生成原始 CSV，便于继续学习数据结构。
  - 新增 `scripts/validate_outputs.ps1`，用于在用户本机运行完整 pipeline 后检查报告和 warehouse 输出是否满足验收标准。
  - 当前 Codex 普通权限再次运行 pipeline，仍因 Docker pipe 访问被拒绝失败；提升权限审批超时，因此无法由 Codex 直接完成 Docker 验证。
  - 用户本机运行后，数据生成成功，但 Spark ETL 阶段失败：官方 Spark 镜像中 `spark-submit` 不在 `PATH`。
  - 将 `docker-compose.yml` 中的 ETL 与质量检查命令改为 `/opt/spark/bin/spark-submit` 绝对路径。
  - 用户本机重新运行 pipeline 成功：data-seed、spark-etl、quality-check 全部完成。
  - 数据质量检查 9 项全部 PASS。
  - 用户本机运行 `scripts/validate_outputs.ps1` 成功，reports 和 warehouse 输出全部满足验收标准。
  - 重新运行 `docker compose config`，通过。
  - 重新运行 Python 语法校验，通过。
- 创建/修改的文件：
  - `docker-compose.yml`
  - `.gitignore`
  - `.dockerignore`
  - `scripts/run_pipeline.ps1`
  - `jobs/generate_data.py`
  - `jobs/spark_etl.py`
  - `jobs/quality_checks.py`
  - `sql/dws_trade_user_day.sql`
  - `sql/dws_traffic_sku_day.sql`
  - `sql/ads_daily_overview.sql`
  - `sql/ads_top_skus.sql`
  - `sql/ads_channel_funnel.sql`
  - `README.md`
  - `docs/learning_guide.md`
  - `docs/data_model.md`
  - `docs/runbook.md`

## 测试结果
| 测试 | 输入 | 预期结果 | 实际结果 | 状态 |
|------|------|---------|---------|------|
| 规划文件创建 | 用户提出数据开发求职项目目标 | 生成三个规划文件 | 已生成 | 通过 |
| Python 语法校验 | `python -m py_compile jobs/*.py` | 无语法错误 | 通过 | 通过 |
| Docker Compose 配置校验 | `docker compose config` | Compose 配置可解析 | 通过，有 Docker config 权限警告 | 通过 |
| 模拟数据生成 | `python jobs/generate_data.py` | 生成四张原始 CSV | users=500, products=120, events=5000, orders=900 | 通过 |
| Docker Spark 闭环 | `scripts/run_pipeline.ps1` | 完成 Spark ETL 和质量检查 | 当前会话无法连接 Docker daemon，权限审批超时 | 未完成 |
| 修复后 Compose 配置校验 | `docker compose config` | 官方 Spark 镜像配置可解析 | 通过，有 Docker config 权限警告 | 通过 |
| 本机原始数据兜底生成 | `scripts/generate_data_local.ps1` | 生成 raw CSV | 通过 | 通过 |
| PowerShell 脚本解析 | `run_pipeline.ps1`、`validate_outputs.ps1` | 脚本可解析 | 通过 | 通过 |
| Codex 内运行 pipeline | `scripts/run_pipeline.ps1` | 完整 Docker 闭环 | Docker pipe Access is denied | 未完成 |
| 用户本机 pipeline | `scripts/run_pipeline.ps1` | 完整 Docker 闭环 | data-seed 通过，spark-etl 因 `spark-submit` 不在 PATH 失败 | 未完成 |
| 用户本机 pipeline 复测 | `scripts/run_pipeline.ps1` | 完整 Docker 闭环 | Spark ETL 完成，质量检查全 PASS | 通过 |
| 用户本机输出验收 | `scripts/validate_outputs.ps1` | reports 和 warehouse 输出完整 | 全部 OK | 通过 |

## 错误日志
| 时间戳 | 错误 | 尝试次数 | 解决方案 |
|--------|------|---------|---------|
| 2026-05-06 | git status 提示当前目录不是 Git 仓库 | 1 | 已记录；后续创建项目骨架时再决定是否初始化 Git |
| 2026-05-06 | Docker daemon 访问被拒绝，提示 Windows pipe Access is denied | 1 | 请求提升权限运行一键脚本，但审批超时 |
| 2026-05-06 | 本机 Python 未安装 PySpark | 1 | Spark ETL 设计为通过 Docker 镜像运行，不依赖本机 PySpark |
| 2026-05-06 | 用户本机拉取 `bitnami/spark:3.5.1` 失败，出现 429、not found、invalid descriptor | 1 | 替换为 Docker 官方 `spark:3.5.8-python3`，并改成单镜像 local 模式 |
| 2026-05-06 | 用户本机拉取 `spark:3.5.8-python3` 仍被 `docker.xuanyuan.me` 返回 429 Too Many Requests | 1 | 增加镜像预检与报错指引；需要用户修复 Docker Desktop registry mirror 后重试 |
| 2026-05-06 | Codex 当前进程访问 Docker daemon 被拒绝 | 2 | 已尝试提升权限但审批超时；需要用户本机 PowerShell 运行 pipeline 和验收脚本 |
| 2026-05-06 | 官方 Spark 镜像中 `spark-submit` 不在 PATH | 1 | 改用 `/opt/spark/bin/spark-submit` 绝对路径 |

## 五问重启检查
| 问题 | 答案 |
|------|------|
| 我在哪里？ | 阶段 3 已完成，准备进入阶段 4：实时链路与调度治理 |
| 我要去哪里？ | 进入 Airflow/Kafka/Flink 扩展，并继续完善求职材料 |
| 目标是什么？ | 构建一个服务于大数据开发实习求职的可运行数据开发项目 |
| 我学到了什么？ | 见 findings.md |
| 我做了什么？ | 创建并跑通最小闭环项目：raw 数据、ODS/DWD/DWS/ADS、ADS 报表、质量检查和验收脚本 |

---
*每个阶段完成后或遇到错误时更新此文件*
