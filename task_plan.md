# 任务计划：大数据开发实习作品项目

## 目标
构建一个可写进简历、可本地演示、覆盖离线数仓与实时数据处理的大数据开发项目，用于投递大数据开发/数据仓库/数据工程实习。

## 当前阶段
阶段 4

## 项目定位
- 项目名称：PulseMall 实时电商数据仓库与指标服务平台
- 目标岗位：大数据开发实习生、数据仓库开发实习生、数据工程实习生
- 业务场景：模拟电商用户行为、交易、商品、营销活动数据，建设离线+实时数仓，产出核心指标和可查询的数据服务
- 简历亮点：Kafka 实时采集、Flink 实时计算、Spark/Hive 离线 ETL、Airflow 调度、维度建模、数据质量校验、ClickHouse/Doris 查询加速、可观测与项目文档

## 各阶段

### 阶段 1：需求与岗位信号
- [x] 理解用户目标：做数据开发项目，服务于大数据开发相关实习求职
- [x] 调研近期岗位要求，提炼项目应覆盖的技术与业务能力
- [x] 将发现记录到 findings.md
- **状态：** complete

### 阶段 2：项目范围与技术方案
- [x] 确定项目主题：电商实时数仓与指标服务平台
- [x] 确定核心技术栈与分阶段实现路线
- [x] 基于当前请求裁剪为最小运行闭环版本
- [x] 决定优先用 Docker Compose 部署 Spark 与任务容器
- **状态：** complete

### 阶段 3：项目骨架与数据闭环
- [x] 创建代码目录结构和 README
- [x] 生成或接入模拟电商数据集
- [x] 实现 ODS 原始层、DWD 明细层、DWS 汇总层、ADS 应用层的表设计
- [x] 实现最小离线 ETL 闭环：采集 -> 清洗 -> 建模 -> 指标输出
- [x] 增加数据质量检查脚本
- [x] 在用户本机 Docker 环境完成 Spark 容器实际运行验证
- **状态：** complete

### 阶段 4：实时链路与调度治理
- [ ] 增加 Kafka 数据生产者
- [ ] 使用 Flink 计算实时 GMV、UV、转化率、热销商品等指标
- [ ] 使用 Airflow 编排离线任务
- [ ] 增加数据质量检查、失败重跑、日志和运行说明
- **状态：** pending

### 阶段 5：性能、文档与求职材料
- [ ] 增加 SQL 优化或任务调优记录
- [ ] 生成架构图、数据流图、表分层说明和指标口径文档
- [ ] 写简历项目描述、面试讲解稿和常见追问答案
- [ ] 验证项目可以按 README 从零运行
- **状态：** pending

## 推荐技术方案
| 模块 | 推荐选择 | 说明 |
|------|---------|------|
| 数据源 | Python/Faker 生成电商行为、订单、商品、活动数据 | 保证可复现，避免依赖外部接口 |
| 实时采集 | Kafka 或 Redpanda | Redpanda 更轻量，Kafka 生态表达更强 |
| 实时计算 | Flink SQL 或 PyFlink | 对齐大数据开发岗位的实时数仓要求 |
| 离线计算 | Spark SQL + Hive Metastore | 展示 Hive/Spark/SQL 能力 |
| 存储 | 本地文件/MinIO + Parquet，后续可接 Iceberg | 先可运行，再扩展数据湖能力 |
| OLAP | ClickHouse 或 Doris | 展示指标查询、宽表和分析服务 |
| 调度 | Airflow | 展示工程化 ETL 调度与依赖管理 |
| 质量 | Great Expectations 或自写 SQL 校验 | 展示数据质量意识 |
| 展示 | Superset/Metabase 或 SQL 报表 | 求职演示用，重点不在前端 |

## 核心产出
- 可运行代码仓库
- 一键启动或分步启动说明
- 数仓分层建模文档
- 实时与离线指标 SQL
- Spark Docker Compose 运行环境
- 数据质量报告
- 简历项目描述与面试讲解稿

## 关键问题
1. 用户当前更熟悉 Java、Python、Scala 还是 SQL？
2. 用户电脑是否能运行 Docker？内存是否大于等于 16GB？
3. 希望项目周期是 2 周、4 周还是 6 周？
4. 目标投递偏国内互联网大数据开发，还是海外 Data Engineering Intern？

## 已做决策
| 决策 | 理由 |
|------|------|
| 选择电商实时数仓作为项目主题 | 岗位中常见业务场景，容易展示业务理解、维度建模、实时/离线链路 |
| 先做可运行闭环，再扩展组件 | 避免项目变成堆技术名词，优先形成简历可信度 |
| 同时覆盖 Spark/Hive/Flink/Kafka/Airflow | 与近期大数据开发、数据仓库、数据工程实习要求高度重合 |
| 最小闭环先使用 Spark + Parquet 分层，不立即引入 Hive/Kafka/Flink | 降低本机资源消耗，先保证采集、清洗、汇总、指标、质量检查完整 |
| 使用 Docker Compose 部署 Spark 任务容器 | 满足可复现运行环境，减少本机依赖安装成本 |
| 将默认 Spark 镜像改为 Docker 官方 `spark:3.5.8-python3`，并使用 local 模式 | 用户本机镜像源拉取 Bitnami Spark 失败；官方单镜像方案更稳、更轻 |

## 遇到的错误
| 错误 | 尝试次数 | 解决方案 |
|------|---------|---------|
| git status 提示当前目录不是 Git 仓库 | 1 | 记录现状；后续创建项目骨架时再决定是否初始化 Git |
| Docker daemon 访问被 Windows 权限拦截 | 1 | 已请求提升权限，但审批超时；保留 README 中的本机运行命令供用户执行 |
| 本机 Python 未安装 PySpark | 1 | Spark ETL 依赖 Docker 中的 Spark 镜像运行，不要求本机安装 PySpark |
| 用户本机拉取 `bitnami/spark:3.5.1` 失败 | 1 | 已替换为 Docker 官方 `spark:3.5.8-python3`，并修复脚本失败处理 |
| 用户本机拉取 `spark:3.5.8-python3` 仍被 `docker.xuanyuan.me` 限流 | 1 | 已增加镜像预检与清晰报错；需要修复 Docker Desktop 的 registry mirror 后重试 |
| 官方 Spark 镜像中 `spark-submit` 不在 PATH | 1 | 已改用 `/opt/spark/bin/spark-submit` 绝对路径 |

## 备注
- 随着进度更新阶段状态：pending -> in_progress -> complete
- 做重大决策前重新读取此计划
- 记录所有错误，避免重复
