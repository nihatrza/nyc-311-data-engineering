"""Orchestration for the NYC 311 Gold layer."""
from pathlib import Path

from .database import silver_view_exists


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SQL_STEPS = [
    ("Dimensions", PROJECT_ROOT / "sql/dimensions/gold_dimensions.sql"),
    ("Fact table", PROJECT_ROOT / "sql/facts/fact_service_requests.sql"),
    ("Analytics", PROJECT_ROOT / "sql/analytics/gold_kpis.sql"),
    ("Quality audits", PROJECT_ROOT / "sql/analytics/gold_quality_audits.sql"),
]


def run_gold_pipeline(connection, execute=False):
    if execute is not True:
        raise RuntimeError(
            "Gold execution is disabled. Pass execute=True explicitly."
        )

    if not silver_view_exists(connection):
        raise RuntimeError(
            "silver_service_requests view is missing. "
            "Configure the Silver source before running Gold."
        )

    for step_name, sql_path in SQL_STEPS:
        if not sql_path.exists():
            raise FileNotFoundError(f"SQL file not found: {sql_path}")

        sql_script = sql_path.read_text(encoding="utf-8")
        if not sql_script.strip():
            raise ValueError(f"SQL file is empty: {sql_path}")

        print(f"[RUNNING] {step_name}")
        statements = connection.extract_statements(sql_script)

        for statement in statements:
            connection.execute(statement.query)

        print(f"[COMPLETED] {step_name}")

    print("Gold pipeline execution completed.")
