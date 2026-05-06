# 运行与排错手册

## 一键运行

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1
```

脚本会自动执行：

1. 校验 Docker Compose 配置。
2. 生成原始 CSV。
3. 运行 Spark ETL。
4. 运行质量检查。
5. 清理 Docker 服务。

脚本会先检查 `spark:3.5.8-python3` 是否已经存在于本地；如果没有，会先执行 `docker pull`。这样可以在真正跑任务前尽早暴露镜像源问题。

## 分步运行

```powershell
docker compose run --rm data-seed
docker compose run --rm spark-etl
docker compose run --rm quality-check
docker compose down
```

## 常见问题

### 0. 如何判断是不是走了代理或镜像源

先看报错 URL：

```text
https://docker.xuanyuan.me/v2/library/spark/manifests/...
```

如果 Docker 拉取 `docker.io/library/spark`，但实际请求出现在 `docker.xuanyuan.me`，这通常不是项目代码代理，而是 Docker daemon 配置了 registry mirror。它和系统环境变量里的 `HTTP_PROXY`、`HTTPS_PROXY` 不是一回事。

可以用下面命令查看 Docker daemon 暴露的信息：

```powershell
docker info | findstr /i "Registry Mirrors Proxy HTTP HTTPS"
```

也可以在 Docker Desktop -> Settings -> Docker Engine 里检查是否有：

```json
{
  "registry-mirrors": [
    "https://docker.xuanyuan.me"
  ]
}
```

如果有，把失效或限流的 mirror 删除，或替换为你能稳定访问的镜像源，然后 Apply & Restart。

### 1. Bitnami Spark 镜像拉取失败

现象：

```text
failed to resolve reference "docker.io/bitnami/spark:3.5.1"
429 Too Many Requests
```

原因：Bitnami 的 Spark 镜像免费标签已经不稳定，不适合作为学习项目的默认镜像。

解决：当前项目已改用 Docker 官方镜像：

```text
spark:3.5.8-python3
```

### 2. Docker 提示配置文件 Access is denied

现象：

```text
WARNING: Error loading config file: open C:\Users\...\ .docker\config.json: Access is denied.
```

如果命令仍然能继续执行，可以先忽略。它通常是 Docker Desktop 配置文件权限警告。

### 3. 镜像不存在或拉取失败

本项目使用：

- `spark:3.5.8-python3`

第一次运行需要 Docker 拉取镜像。确认 Docker Desktop 已登录并能访问镜像仓库。

如果日志里出现类似地址：

```text
https://docker.xuanyuan.me/...
429 Too Many Requests
```

说明 Docker Desktop 正在通过第三方镜像代理拉取镜像，并且代理被限流。可以打开 Docker Desktop -> Settings -> Docker Engine，检查 `registry-mirrors` 配置，临时移除不可用代理或换成你能稳定访问的镜像源，然后 Apply & Restart。

修复后先单独测试：

```powershell
docker pull spark:3.5.8-python3
```

这条命令成功后再运行项目脚本。

### 4. 已经有其他 Spark 镜像

如果你本地已经有另一个可用的 Spark Python 镜像，可以不修改 `docker-compose.yml`，直接指定环境变量：

```powershell
$env:SPARK_IMAGE="你的镜像名:标签"
powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1
```

### 5. `spark-submit: command not found`

现象：

```text
bash: line 1: spark-submit: command not found
```

原因：Docker 官方 Spark 镜像中 Spark 可执行文件可能没有加入 `PATH`。

解决：当前项目已在 `docker-compose.yml` 中使用绝对路径：

```text
/opt/spark/bin/spark-submit
```

### 6. Docker 镜像还没好，但想先看数据

可以先用本机 Python 生成原始数据：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\generate_data_local.ps1
```

这一步只生成 `data/raw/*.csv`，不运行 Spark ETL。

### 7. 想重新生成数据

Docker 可用时直接重新运行：

```powershell
docker compose run --rm data-seed
```

数据生成脚本使用固定随机种子，因此每次生成结果一致。这样方便你学习和复现实验。

### 8. 想清理运行产物

删除以下目录中的生成文件：

```text
data/raw/
warehouse/
reports/
```

保留 `.gitkeep` 即可。

## 验收标准

可以先运行自动验收脚本：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\validate_outputs.ps1
```

运行完成后至少应该看到：

- `data/raw/users.csv`
- `data/raw/products.csv`
- `data/raw/events.csv`
- `data/raw/orders.csv`
- `warehouse/ods/`
- `warehouse/dwd/`
- `warehouse/dws/`
- `warehouse/ads/`
- `reports/data_quality.md`
- `reports/ads_daily_overview/part-*.csv`
- `reports/ads_top_skus/part-*.csv`
- `reports/ads_channel_funnel/part-*.csv`
