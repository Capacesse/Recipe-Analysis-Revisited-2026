"""Are wrong counts recognised, and are lucky averages treated fairly?"""

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pytest

SQL = Path(__file__).parent.parent / "sql"


def step(db, name):
    db.execute((SQL / name).read_text(encoding="utf-8"))


def test_rule_agrees_with_trying_every_possible_sum_of_stars():
    rows = [(f"{n}-{tenths}", tenths / 10, n) for n in range(1, 61) for tenths in range(10, 51)]
    recipes = pd.DataFrame(rows, columns=["url", "avg_rating", "total_ratings"]).assign(reviews=0)
    first_version = pd.DataFrame({"url": ["none"], "n_ratings": [1]})
    db = duckdb.connect()
    db.register("recipes", recipes)
    db.register("first_version", first_version)
    step(db, "2_ratings.sql")
    called_impossible = dict(db.execute("select url, impossible_average from ratings").fetchall())
    for name, average, n in rows:
        can_happen = any(abs(stars / n - average) <= 0.05 + 1e-9 for stars in range(n, 5 * n + 1))
        assert called_impossible[name] == (not can_happen), f"{average} from {n} ratings"


@pytest.mark.parametrize("name, shown, ratings, stars", [
    ("Chicken Marsala", 6, 6002, 4.6),
    ("World's Best Lasagna", 20, 20938, 4.8),
])
def test_known_recipes_get_their_real_count(db, name, shown, ratings, stars):
    assert db.execute("select shown, ratings, stars from ratings join recipes using (url) where name = ?", [name]).fetchall() == [(shown, ratings, stars)]


def test_first_file_alone_is_enough_to_catch_most_wrong_counts(db):
    found, known = db.execute("select sum((impossible_average or more_reviews_than_ratings)::int), count(*) from ratings where first_version >= 1000").fetchall()[0]
    assert (found, known) == (306, 354)


def test_share_of_luck_is_found_again_in_made_up_ratings():
    """200,000 invented recipes: spread of 0.2 stars between recipes, 0.8 between people. So 0.8² / 0.2² = 16 ratings are half luck."""
    chance = np.random.default_rng(1)
    n = chance.integers(1, 200, 200_000)
    stars = chance.normal(4.5, 0.2, len(n)) + chance.normal(0, 0.8, len(n)) / np.sqrt(n)
    db = duckdb.connect()
    db.register("ratings", pd.DataFrame({"url": range(len(n)), "stars": stars, "shown": n, "ratings": n, "popular": False}))
    db.execute("create table dishes (url int, minutes int, ingredients int)")
    step(db, "4_stars.sql")
    assert db.execute("select weight from noise").fetchall()[0][0] == pytest.approx(16, rel=0.05)
