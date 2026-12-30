"""A check that never complains is worthless. So plant a fault for each check, and see that it is found."""

import pytest

from build import ROOT, failed_checks

ONE = "url = (select min(url) from {})"
FAULTS = {
    "averages_are_possible": "update ratings set stars = 4.6, ratings = 6 where " + ONE.format("ratings"),
    "counts_are_cut_to_thousands": "update ratings set shown = shown + 1 where url = (select min(url) from ratings where first_version >= 1000)",
    "every_recipe_has_ingredients": "update dishes set ingredients = 0 where " + ONE.format("dishes"),
    "fair_stars_stay_between": "update reliable set fair_stars = 5.1 where " + ONE.format("reliable"),
    "no_false_alarm": "update ratings set impossible_average = true where url = (select min(url) from ratings where first_version < 1000)",
    "no_recipe_lost": "delete from recipes where " + ONE.format("recipes"),
    "recipe_only_once": "insert into recipes from recipes where " + ONE.format("recipes"),
    "stars_between_1_and_5": "update ratings set stars = 0 where " + ONE.format("ratings"),
    "work_fits_into_total_time": "update dishes set minutes_of_work = minutes + 1 where url = (select min(url) from dishes where minutes >= minutes_of_work and minutes > 0)",
}


def test_every_check_has_a_planted_fault():
    assert {path.stem for path in (ROOT / "sql" / "checks").glob("*.sql")} == set(FAULTS)


def test_the_real_data_passes(db):
    assert failed_checks(db) == {}


@pytest.mark.parametrize("check", FAULTS)
def test_finds_the_planted_fault(db, check):
    db.execute("begin")
    try:
        db.execute(FAULTS[check])
        assert check in failed_checks(db)
    finally:
        db.execute("rollback")
