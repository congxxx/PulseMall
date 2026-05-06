# 发现与决策

## 需求
- 用户想做一个数据开发项目，目标是寻找大数据开发相关实习。
- 项目应服务于求职，而不是单纯学习；需要能写进简历、能演示、能经得起面试追问。
- 当前工作区为空，适合从项目规划与骨架开始。

## 岗位信号
- 近期大数据开发实习岗位普遍要求熟悉 SQL、Hive、Hadoop、Spark、Flink、Kafka 等大数据生态组件。
- 数据仓库方向强调数仓实施方法论、分层建模、业务理解、ETL 开发、实时数仓和指标体系。
- 数据工程方向还常见 Airflow 调度、Spark/Hive 查询优化、数据流依赖管理、BI/报表支持和数据质量保障。
- 国内互联网岗位更强调 Hive/Flink/数据仓库/数据治理/业务指标；海外 Data Engineering Intern 更常见 Spark/Hive/Airflow/BI/自动化/沟通协作。

## 研究来源
- 牛客网字节跳动“大数据开发实习生（可转正）”：岗位职责提到电商数据仓库、Hive/Flink、实时数仓、ETL；岗位要求提到数据仓库方法论、Hadoop/Hive、SQL、Java/Python。
  来源：https://www.nowcoder.com/jobs/detail/401722
- 得早学就创快手“26届留用实习 - 大数据开发实习生”：职责包括大数据研发、数据仓库架构规划与落地、离线/实时数据及时稳定产出、数据质量；要求包括 Hadoop、Hive SQL、Java/Shell/Python、Spark/MR/Flink/OLAP。
  来源：https://www.deizao.net/m/index/shixixq/jobid/75799
- Visa Data Engineering Intern 2026：技能包括 SQL、Python、Hadoop、Spark、Hive、ETL automation、Apache Airflow、workflow orchestration、Tableau/Power BI；职责包括 Spark/Hive 查询优化、Airflow 管道自动化、数据工作流维护。
  来源：https://tsenta.com/jobs/visa-data-engineering-intern-global-data-office-summer--d4a70b0e-b457-4915-af0d-5089cdee14e8

## 技术决策
| 决策 | 理由 |
|------|------|
| 项目主题定为“实时电商数据仓库与指标服务平台” | 同时覆盖业务建模、离线 ETL、实时计算、指标服务，适合大数据开发实习简历 |
| 采用分阶段实现：最小闭环 -> 实时链路 -> 调度治理 -> 求职包装 | 降低复杂度，保证每个阶段都有可展示成果 |
| 先使用模拟数据 | 稳定可复现，方便展示数据生产、清洗、建模和指标口径 |
| 最小版本使用 Spark + Parquet 落地 ODS/DWD/DWS/ADS | 组件少但链路完整，适合作为第一版可运行项目 |
| 用 Docker Compose 启动 Spark master/worker、Python 产数任务、ETL 任务、质量检查任务 | 降低环境搭建成本，便于跨机器复现 |

## 实现发现
- 已创建 `docker-compose.yml`，最初包含 `spark-master`、`spark-worker`、`data-seed`、`spark-etl`、`quality-check`。
- 用户运行发现 `bitnami/spark:3.5.1` 镜像通过当前镜像源拉取失败，并出现 429 Too Many Requests、not found、invalid descriptor 等错误。
- 已将 Docker Compose 改为使用 Docker 官方 Spark 镜像 `spark:3.5.8-python3`，并改为 Spark local 模式运行，减少镜像数量和镜像源不稳定带来的失败点。
- 已修复 `scripts/run_pipeline.ps1`：每个 Docker 步骤后检查 `$LASTEXITCODE`，失败时立即抛错，避免显示“Pipeline complete”的假成功。
- 用户再次运行后，确认失败处理生效；新的失败点是 Docker Desktop 仍通过 `docker.xuanyuan.me` 拉取官方 Spark 镜像并被 429 限流。
- 已为 `scripts/run_pipeline.ps1` 增加镜像预检和镜像源排错提示。
- 已新增 `scripts/generate_data_local.ps1`，用于在 Docker 镜像不可用时先生成原始数据。
- 已新增 `scripts/validate_outputs.ps1`，用于检查 `reports` 和 `warehouse` 是否满足最小闭环验收标准。
- 用户本机运行后，`data-seed` 通过，`spark-etl` 阶段失败：`spark-submit: command not found`。
- 已将 ETL 与质量检查容器命令改为 `/opt/spark/bin/spark-submit`。
- 用户本机复测成功：Spark ETL 完成，质量检查 9 项全部 PASS，验收脚本确认 `reports` 和 `warehouse` 输出完整。
- 已创建 `jobs/generate_data.py`，可生成用户、商品、行为、订单四类模拟数据。
- 已创建 `jobs/spark_etl.py`，实现 ODS、DWD、DWS、ADS 分层写入和 CSV 报表导出。
- 已创建 `jobs/quality_checks.py`，检查 DWD/ADS 非空、金额数量为正、日期不为空、转化率范围、CSV 报表导出。
- 已创建 `sql/*.sql`，用 Spark SQL 表达 DWS 与 ADS 指标逻辑。
- 已创建 `README.md`、`docs/learning_guide.md`、`docs/data_model.md`、`docs/runbook.md`，用于学习、运行和排错。

## 遇到的问题
| 问题 | 解决方案 |
|------|---------|
| 需要当前岗位信号支撑项目选择 | 已检索并记录近期岗位页面信息 |
| 当前会话无法连接 Docker daemon，提示 Windows pipe Access is denied | 已请求提升权限但审批超时；本地已完成语法、Compose 配置、数据生成验证，完整 Spark 容器运行需用户在本机 PowerShell 执行 |
| 本机 Python 没有 PySpark | 设计上通过 Docker 镜像运行 Spark，不要求本机安装 PySpark |
| 用户本机镜像源拉取 `bitnami/spark:3.5.1` 失败 | 已替换为 Docker 官方 `spark:3.5.8-python3`，并减少到单镜像运行 |
| 用户本机镜像源拉取 `spark:3.5.8-python3` 仍被 `docker.xuanyuan.me` 限流 | 脚本已提前检测并提示；根因需要在 Docker Desktop Docker Engine 设置中移除或替换不可用 registry mirror |
| Codex 当前进程仍无法访问 Docker daemon | 已确认普通权限失败，提升权限审批超时；完整容器验证需要在用户本机 PowerShell 中运行 |
| 官方 Spark 镜像中 `spark-submit` 不在 PATH | 已改为使用 Spark 安装目录下的绝对路径 `/opt/spark/bin/spark-submit` |
| 最小运行闭环是否成功 | 已成功；用户本机 pipeline 和 `validate_outputs.ps1` 均通过 |

## 资源
- Apache Spark / Flink / Kafka / Airflow 官方文档可在实现阶段按需查询。
- 可选数据模拟库：Faker。
- 可选可视化/BI：Superset、Metabase、ClickHouse 客户端。

## 视觉/浏览器发现
- 未进行截图或视觉检查。

---
*每执行2次查看/浏览器/搜索操作后更新此文件*
*防止视觉信息丢失*
