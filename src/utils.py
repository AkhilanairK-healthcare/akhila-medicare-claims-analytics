"""Helpers: DB size check for deployment. Locked MVP spec."""
import os

def check_db_size(db_path: str, max_mb: int = 500) -> dict:
    """Return size info. If the DB is too large for Streamlit Community Cloud / GitHub,
    use a representative sample DB for the live demo and say so in the README."""
    size_mb = os.path.getsize(db_path) / (1024 * 1024) if os.path.exists(db_path) else 0
    return {
        "db_path": db_path,
        "size_mb": round(size_mb, 1),
        "ok_for_demo": size_mb <= max_mb,
        "note": "Use a sample DB for the live demo if too large; full results are in sql/q01-q13.",
    }
