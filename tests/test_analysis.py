"""Are the numbers right? Calculate the important ones in a second way."""

import json

import numpy as np
import pytest
from scipy import stats

from analysis import analyse, difference
from group_version import group_version


def test_saved_results_are_what_the_code_gives(db, summary):
    assert json.loads(json.dumps(analyse(db)[0])) == summary


def test_group_version_gives_the_numbers_in_our_notebook(db):
    cleaned, reliable = group_version(db.sql("select * from all_recipes").df(), db.sql("select * from cuisines").df())
    assert (len(cleaned), len(reliable)) == (13_104, 8_518)
    correlation = reliable[["total_time", "avg_rating", "n_ingredient_lines"]].corr()
    assert round(correlation.loc["total_time", "avg_rating"], 4) == 0.0058
    assert round(correlation.loc["n_ingredient_lines", "avg_rating"], 4) == 0.0973
    cells = reliable.groupby(["time_bucket", "ingredient_bucket"], observed=False).avg_rating.mean()
    assert cells.idxmax() == ("<15 mins", "11-15")
    assert round(cells.max(), 2) == 4.65


@pytest.mark.parametrize("name, rule", [("quick", "minutes <= 30"), ("simple", "ingredients <= 10"), ("both", "minutes <= 30 and ingredients <= 10"), ("waits", "minutes > minutes_of_work")])
def test_effects_agree_with_plain_sql(db, summary, name, rule):
    yes, no, recipes = db.execute(f"select avg(stars) filter ({rule}), avg(stars) filter (not ({rule})), count(*) filter ({rule}) from reliable where main_dish").fetchall()[0]
    assert summary["effects"][name]["stars"] == pytest.approx(yes - no, abs=0.0001)
    assert summary["effects"][name]["recipes"] == recipes


def test_interval_agrees_with_drawing_samples_again():
    """The formula for the 95% interval, against 20,000 random samples drawn from the same values."""
    chance = np.random.default_rng(1)
    a, b = chance.normal(4.5, 0.3, 300), chance.normal(4.4, 0.2, 500)
    again = chance.choice(a, (20_000, 300)).mean(axis=1) - chance.choice(b, (20_000, 500)).mean(axis=1)
    low, high = np.quantile(again, [0.025, 0.975])
    found = difference(a, b)
    assert found["low"] == pytest.approx(low, abs=0.002)
    assert found["high"] == pytest.approx(high, abs=0.002)
    assert found["low"] == stats.ttest_ind(a, b, equal_var=False).confidence_interval().low
