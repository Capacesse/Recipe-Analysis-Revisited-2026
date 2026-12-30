"""Build the tables: read the files, count the ingredients, then run the SQL steps and all checks."""

from pathlib import Path

import duckdb
import pandas as pd

from download import download
from ingredients import food_words, ingredient_lines

ROOT = Path(__file__).parent.parent


def load(db, data):
    for table in ("all_recipes", "cuisines", "first_version"):
        db.execute(f"create or replace table {table} as select * from read_csv('{(data / table).as_posix()}.csv', nullstr = ['NA', ''], sample_size = -1)")


def count_ingredients(db):
    texts = db.sql("select url, ingredients from recipes where ingredients is not null order by url").df()
    foods = food_words(texts.ingredients)
    texts["lines"] = [len(ingredient_lines(text, foods)) for text in texts.ingredients]
    lines = texts[["url", "lines"]]
    db.execute("create or replace table ingredient_lines as select * from lines")


def failed_checks(db):
    """Every file in sql/checks looks for rows that must not exist."""
    failed = {}
    for path in sorted((ROOT / "sql" / "checks").glob("*.sql")):
        rows = db.sql(path.read_text(encoding="utf-8")).df()
        if len(rows):
            failed[path.stem] = rows
    return failed


def build(path=":memory:"):
    db = duckdb.connect(str(path))
    load(db, download())
    for step in sorted((ROOT / "sql").glob("*.sql")):
        db.execute(step.read_text(encoding="utf-8"))
        if step.name.startswith("1_"):
            count_ingredients(db)
    failed = failed_checks(db)
    if failed:
        raise AssertionError("\n\n".join(f"Check failed: {name}\n{rows.head()}" for name, rows in failed.items()))
    return db


def table(db, name) -> pd.DataFrame:
    return db.sql(f"select * from {name} order by all").df()
