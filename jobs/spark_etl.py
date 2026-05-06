from __future__ import annotations

import shutil
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, round as spark_round, to_date, to_timestamp
from pyspark.sql.types import DoubleType, IntegerType, StringType, StructField, StructType


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
WAREHOUSE_DIR = ROOT / "warehouse"
REPORTS_DIR = ROOT / "reports"
SQL_DIR = ROOT / "sql"


def clean_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def overwrite_parquet(df, path: Path) -> None:
    clean_dir(path)
    df.write.mode("overwrite").parquet(str(path))


def overwrite_csv_report(df, path: Path) -> None:
    clean_dir(path)
    df.coalesce(1).write.mode("overwrite").option("header", True).csv(str(path))


def read_sql(name: str) -> str:
    return (SQL_DIR / name).read_text(encoding="utf-8")


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("pulsemall-minimal-warehouse")
        .config("spark.sql.session.timeZone", "Asia/Shanghai")
        .config("spark.sql.sources.partitionOverwriteMode", "dynamic")
        .getOrCreate()
    )


def read_raw_tables(spark: SparkSession) -> dict:
    required_files = ["users.csv", "products.csv", "events.csv", "orders.csv"]
    missing = [name for name in required_files if not (RAW_DIR / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing raw files: {', '.join(missing)}. Run jobs/generate_data.py first.")

    user_schema = StructType(
        [
            StructField("user_id", StringType(), False),
            StructField("register_date", StringType(), True),
            StructField("city", StringType(), True),
            StructField("gender", StringType(), True),
            StructField("age_band", StringType(), True),
        ]
    )
    product_schema = StructType(
        [
            StructField("sku_id", StringType(), False),
            StructField("category", StringType(), True),
            StructField("brand", StringType(), True),
            StructField("price", DoubleType(), True),
        ]
    )
    event_schema = StructType(
        [
            StructField("event_id", StringType(), False),
            StructField("user_id", StringType(), True),
            StructField("sku_id", StringType(), True),
            StructField("event_type", StringType(), True),
            StructField("event_ts", StringType(), True),
            StructField("session_id", StringType(), True),
            StructField("channel", StringType(), True),
        ]
    )
    order_schema = StructType(
        [
            StructField("order_id", StringType(), False),
            StructField("user_id", StringType(), True),
            StructField("sku_id", StringType(), True),
            StructField("order_ts", StringType(), True),
            StructField("quantity", IntegerType(), True),
            StructField("pay_amount", DoubleType(), True),
            StructField("status", StringType(), True),
        ]
    )

    users = spark.read.option("header", True).schema(user_schema).csv(str(RAW_DIR / "users.csv"))
    products = spark.read.option("header", True).schema(product_schema).csv(str(RAW_DIR / "products.csv"))
    events = spark.read.option("header", True).schema(event_schema).csv(str(RAW_DIR / "events.csv"))
    orders = spark.read.option("header", True).schema(order_schema).csv(str(RAW_DIR / "orders.csv"))

    users = users.withColumn("register_date", to_date(col("register_date")))
    events = events.withColumn("event_ts", to_timestamp(col("event_ts"))).withColumn("dt", to_date(col("event_ts")))
    orders = orders.withColumn("order_ts", to_timestamp(col("order_ts"))).withColumn("dt", to_date(col("order_ts")))

    return {"users": users, "products": products, "events": events, "orders": orders}


def build_dwd(raw: dict) -> dict:
    users = raw["users"]
    products = raw["products"]

    dwd_events = (
        raw["events"]
        .filter(col("user_id").isNotNull() & col("sku_id").isNotNull() & col("event_ts").isNotNull())
        .filter(col("event_type").isin("view", "cart", "favorite", "purchase"))
        .join(users.select("user_id", "city", "gender", "age_band"), "user_id", "left")
        .join(products.select("sku_id", "category", "brand"), "sku_id", "left")
    )

    dwd_orders = (
        raw["orders"]
        .filter(col("status") == "paid")
        .filter((col("quantity") > 0) & (col("pay_amount") > 0) & col("order_ts").isNotNull())
        .join(users.select("user_id", "city", "gender", "age_band"), "user_id", "left")
        .join(products.select("sku_id", "category", "brand", "price"), "sku_id", "left")
        .withColumn("unit_price", spark_round(col("pay_amount") / col("quantity"), 2))
    )

    return {"dwd_events": dwd_events, "dwd_orders": dwd_orders}


def main() -> None:
    spark = build_spark()
    spark.sparkContext.setLogLevel("WARN")

    try:
        raw = read_raw_tables(spark)

        print("Writing ODS parquet tables...")
        overwrite_parquet(raw["users"], WAREHOUSE_DIR / "ods" / "ods_users")
        overwrite_parquet(raw["products"], WAREHOUSE_DIR / "ods" / "ods_products")
        overwrite_parquet(raw["events"], WAREHOUSE_DIR / "ods" / "ods_events")
        overwrite_parquet(raw["orders"], WAREHOUSE_DIR / "ods" / "ods_orders")

        dwd = build_dwd(raw)
        print("Writing DWD parquet tables...")
        overwrite_parquet(dwd["dwd_events"], WAREHOUSE_DIR / "dwd" / "dwd_events")
        overwrite_parquet(dwd["dwd_orders"], WAREHOUSE_DIR / "dwd" / "dwd_orders")

        dwd["dwd_events"].createOrReplaceTempView("dwd_events")
        dwd["dwd_orders"].createOrReplaceTempView("dwd_orders")

        print("Running DWS and ADS Spark SQL...")
        dws_trade_user_day = spark.sql(read_sql("dws_trade_user_day.sql"))
        dws_traffic_sku_day = spark.sql(read_sql("dws_traffic_sku_day.sql"))
        ads_daily_overview = spark.sql(read_sql("ads_daily_overview.sql"))
        ads_top_skus = spark.sql(read_sql("ads_top_skus.sql"))
        ads_channel_funnel = spark.sql(read_sql("ads_channel_funnel.sql"))

        overwrite_parquet(dws_trade_user_day, WAREHOUSE_DIR / "dws" / "dws_trade_user_day")
        overwrite_parquet(dws_traffic_sku_day, WAREHOUSE_DIR / "dws" / "dws_traffic_sku_day")
        overwrite_parquet(ads_daily_overview, WAREHOUSE_DIR / "ads" / "ads_daily_overview")
        overwrite_parquet(ads_top_skus, WAREHOUSE_DIR / "ads" / "ads_top_skus")
        overwrite_parquet(ads_channel_funnel, WAREHOUSE_DIR / "ads" / "ads_channel_funnel")

        overwrite_csv_report(ads_daily_overview, REPORTS_DIR / "ads_daily_overview")
        overwrite_csv_report(ads_top_skus, REPORTS_DIR / "ads_top_skus")
        overwrite_csv_report(ads_channel_funnel, REPORTS_DIR / "ads_channel_funnel")

        print("Minimal warehouse pipeline finished.")
        print("ADS daily overview:")
        ads_daily_overview.show(truncate=False)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
