"""Tiny DB helper. MySQL via SQLAlchemy+PyMySQL (real use); sqlite:///file.db (offline testing)."""
import os
import pandas as pd

DEFAULT_URL = "mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/job_market?charset=utf8mb4"

def get_url():
    return os.environ.get("DB_URL", DEFAULT_URL)

def connect(url=None):
    url = url or get_url()
    if url.startswith("sqlite:///"):
        import sqlite3
        return sqlite3.connect(url.replace("sqlite:///", "", 1)), "sqlite"
    from sqlalchemy import create_engine          # pip install sqlalchemy pymysql
    return create_engine(url), "mysql"

def read_sql(sql, con, kind):
    if kind == "mysql":
        from sqlalchemy import text
        sql = text(sql)
    return pd.read_sql_query(sql, con)

def execute_many(statements, con, kind):
    if kind == "mysql":
        from sqlalchemy import text
        with con.begin() as c:
            for s in statements: c.execute(text(s))
    else:
        for s in statements: con.execute(s)
        con.commit()
