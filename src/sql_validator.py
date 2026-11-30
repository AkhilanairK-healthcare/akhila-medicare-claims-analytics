"""SQL validation - parser-based, not keyword-only. Locked MVP spec.
Fixed 2026-11-30: CTE names (WITH rates AS ...) are not real tables, so they are excluded from the table check.
"""
import sqlglot
from sqlglot import exp

ALLOWED_TABLES = {"all_claims"}
FORBIDDEN = {"insert", "update", "delete", "drop", "alter", "create", "truncate", "attach", "pragma"}
DEFAULT_LIMIT = 20
MAX_LIMIT = 100
TIMEOUT_SECONDS = 10

def validate_sql(sql: str) -> str:
    """Return SQL if safe, else raise ValueError."""
    if not sql or not sql.strip():
        raise ValueError("Empty SQL.")
    if sql.strip().rstrip(";").count(";") > 0:
        raise ValueError("Only one statement is allowed.")
    parsed = sqlglot.parse_one(sql, read="sqlite")
    if parsed is None:
        raise ValueError("Could not parse SQL.")
    if parsed.key.upper() != "SELECT":
        raise ValueError("Only SELECT queries are allowed.")
    text = sql.lower()
    if any(w in text for w in FORBIDDEN):
        raise ValueError("Write operations are not allowed.")
    # CTE names are not real tables - exclude them
    cte_names = {c.alias_or_name.lower() for c in parsed.find_all(exp.CTE)}
    tables = {t.name.lower() for t in parsed.find_all(exp.Table)} - cte_names
    if not tables or not tables.issubset(ALLOWED_TABLES):
        raise ValueError(f"Only these tables are allowed: {sorted(ALLOWED_TABLES)}")
    return sql

def apply_row_limit(sql: str) -> str:
    """Enforce default 20 rows, maximum 100 rows."""
    parsed = sqlglot.parse_one(sql, read="sqlite")
    limit = parsed.args.get("limit")
    if limit is None:
        return sql.rstrip().rstrip(";") + f" LIMIT {DEFAULT_LIMIT}"
    try:
        n = int(limit.expression.name)
    except Exception:
        return sql.rstrip().rstrip(";") + f" LIMIT {DEFAULT_LIMIT}"
    if n > MAX_LIMIT:
        parsed.set("limit", sqlglot.exp.Limit(expression=sqlglot.exp.Literal.number(MAX_LIMIT)))
        return parsed.sql(dialect="sqlite")
    return sql
