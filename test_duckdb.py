import duckdb

con = duckdb.connect(":memory:")
con.execute("create table t as select 1 as id, 'ok' as status")
print("DuckDB version:", duckdb.__version__)
print(con.execute("select * from t").fetchall())
