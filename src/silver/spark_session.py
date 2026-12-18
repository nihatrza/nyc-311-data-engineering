
import os
import sys

from pyspark.sql import SparkSession


APP_NAME = "NYC_311_Data_Engineering"
MASTER = "local[*]"
DRIVER_MEMORY = "6g"
SHUFFLE_PARTITIONS = "8"


def create_spark_session():
    """
    Create and return the NYC 311 Spark session.
    """

    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

    spark = (
        SparkSession.builder
        .appName(APP_NAME)
        .master(MASTER)
        .config("spark.driver.memory", DRIVER_MEMORY)
        .config(
            "spark.sql.shuffle.partitions",
            str(SHUFFLE_PARTITIONS),
        )
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    return spark


def stop_spark_session(spark):
    """
    Stop an active Spark session safely.
    """

    if spark is not None:
        spark.stop()
