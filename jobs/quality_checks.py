from __future__ import annotations

from datetime import datetime
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import col


ROOT = Path(__file__).resolve().parents[1]
WAREHOUSE_DIR = ROOT / "warehouse"
REPORTS_DIR = ROOT / "reports"


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("pulsemall-quality-checks")
        .config("spark.sql.session.timeZone", "Asia/Shanghai")
        .getOrCreate()
    )


def record(checks: list[dict], name: str, passed: bool, detail: str) -> None:
    checks.append({"name": name, "passed": passed, "detail": detail})
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}: {detail}")


def write_report(checks: list[dict]) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    rows = [
        "# PulseMall 数据质量报告",
        "",
        f"- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 检查项数量：{len(checks)}",
        f"- 通过数量：{sum(1 for item in checks if item['passed'])}",
        "",
        "| 检查项 | 状态 | 详情 |",
        "|------|------|------|",
    ]
    for item in checks:
        status = "通过" if item["passed"] else "失败"
        rows.append(f"| {item['name']} | {status} | {item['detail']} |")

    (REPORTS_DIR / "data_quality.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def main() -> None:
    spark = build_spark()
    spark.sparkContext.setLogLevel("WARN")
    checks: list[dict] = []

    try:
        dwd_orders = spark.read.parquet(str(WAREHOUSE_DIR / "dwd" / "dwd_orders"))
        dwd_events = spark.read.parquet(str(WAREHOUSE_DIR / "dwd" / "dwd_events"))
        ads_daily = spark.read.parquet(str(WAREHOUSE_DIR / "ads" / "ads_daily_overview"))
        ads_top_skus = spark.read.parquet(str(WAREHOUSE_DIR / "ads" / "ads_top_skus"))
        ads_channel = spark.read.parquet(str(WAREHOUSE_DIR / "ads" / "ads_channel_funnel"))

        record(checks, "DWD 订单表非空", dwd_orders.count() > 0, f"rows={dwd_orders.count()}")
        record(checks, "DWD 行为表非空", dwd_events.count() > 0, f"rows={dwd_events.count()}")
        record(checks, "ADS 日汇总非空", ads_daily.count() > 0, f"rows={ads_daily.count()}")
        record(checks, "ADS Top SKU 非空", ads_top_skus.count() > 0, f"rows={ads_top_skus.count()}")
        record(checks, "ADS 渠道漏斗非空", ads_channel.count() > 0, f"rows={ads_channel.count()}")

        negative_order_rows = dwd_orders.filter((col("quantity") <= 0) | (col("pay_amount") <= 0)).count()
        record(checks, "DWD 订单金额与数量为正", negative_order_rows == 0, f"bad_rows={negative_order_rows}")

        null_dt_rows = ads_daily.filter(col("dt").isNull()).count()
        record(checks, "ADS 日汇总日期不为空", null_dt_rows == 0, f"null_dt_rows={null_dt_rows}")

        invalid_rate_rows = ads_daily.filter((col("conversion_rate") < 0) | (col("conversion_rate") > 1)).count()
        record(checks, "ADS 转化率在 0 到 1 之间", invalid_rate_rows == 0, f"bad_rows={invalid_rate_rows}")

        report_dirs = ["ads_daily_overview", "ads_top_skus", "ads_channel_funnel"]
        missing_reports = [name for name in report_dirs if not list((REPORTS_DIR / name).glob("part-*.csv"))]
        record(checks, "CSV 报表已导出", not missing_reports, f"missing={missing_reports or 'none'}")

        write_report(checks)
        if not all(item["passed"] for item in checks):
            raise SystemExit(1)

        print(f"Data quality report written to {REPORTS_DIR / 'data_quality.md'}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
