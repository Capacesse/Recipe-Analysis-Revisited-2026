"""Compare before and after, and answer the question again. Everything that the README says comes from here."""

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from group_version import count_ingredients, group_version

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
CELL = ("<15 mins", "11-15")  # the group's highest-rated cell


def difference(a, b):
    """Difference between two averages, with its 95% interval (Welch's t-test, which allows different spreads)."""
    interval = stats.ttest_ind(a, b, equal_var=False).confidence_interval()
    return {"stars": a.mean() - b.mean(), "low": interval.low, "high": interval.high, "recipes": len(a), "others": len(b)}


def counts(db):
    """How many recipes each problem touched."""

    def one(query):
        return db.execute(query).fetchall()[0]

    known, known_popular, found, false_alarms = one("""
        select count(*), sum((first_version >= 1000)::int), sum((first_version >= 1000 and (impossible_average or more_reviews_than_ratings))::int),
               sum((first_version < 1000 and (impossible_average or more_reviews_than_ratings))::int)
        from ratings where first_version is not null""")
    elsewhere = one("select count(*) from ratings where popular and first_version is null")[0]
    return {
        "recipes": one("select count(*) from recipes")[0],
        "only_in_second_file": one("select count(*) from cuisines anti join all_recipes using (url)")[0],
        "popular": one("select count(*) from ratings where popular")[0],
        "known": known,
        "known_popular": int(known_popular),
        "found_by_rules": int(found),
        "false_alarms": int(false_alarms),
        "found_elsewhere": elsewhere,
        "probably_still_wrong": round(elsewhere * (known_popular / found - 1)),  # if the rules miss as many there as where the count is known
        "with_waiting": one("select count(*) from dishes where minutes_of_waiting > 0")[0],
        "with_waiting_share": one("select avg((minutes_of_waiting > 0)::int) from dishes")[0],
        "luck_weight": one("select weight from noise")[0],
        "reliable": one("select count(*) from reliable")[0],
        "main_dishes": one("select count(*) from reliable where main_dish")[0],
    }


def before(db):
    """The group's numbers, and what they look like with the repaired data."""
    cleaned, reliable = group_version(db.sql("select * from all_recipes").df(), db.sql("select * from cuisines").df())
    facts = db.sql("select url, d.ingredients as real_ingredients, d.main_dish, r.ratings as real_ratings, r.popular from dishes d join ratings r using (url)").df()
    repaired = cleaned.merge(facts, on="url")
    repaired["time"] = pd.qcut(repaired.total_time, 4, labels=["very fast", "fast", "medium", "slow"])
    top = reliable[reliable.is_top_actionable]
    rest = reliable[~reliable.is_top_actionable]
    cell = reliable[(reliable.time_bucket == CELL[0]) & (reliable.ingredient_bucket == CELL[1])].merge(facts, on="url")
    best = reliable.sort_values("ultimate_score", ascending=False).head(25).merge(facts, on="url")
    return {
        "cleaned": len(cleaned),
        "reliable": len(reliable),
        "popular": int(repaired.popular.sum()),
        "popular_removed": int((repaired.popular & (repaired.total_ratings < 10)).sum()),
        "highest_count": int(cleaned.total_ratings.max()),
        "r_time": reliable[["total_time", "avg_rating"]].corr().iloc[0, 1],
        "r_ingredients": reliable[["n_ingredient_lines", "avg_rating"]].corr().iloc[0, 1],
        "ingredients": cleaned.n_ingredient_lines.mean(),
        "ingredients_now": repaired.real_ingredients.mean(),
        "ratings_by_time": repaired.groupby("time", observed=True).agg(shown=("total_ratings", "mean"), real=("real_ratings", "mean")).round(0).T.to_dict(),
        "cell_recipes": len(cell),
        "cell_stars": cell.avg_rating.mean(),
        "cell_really_11_to_15": int(cell.real_ingredients.between(11, 15).sum()),
        "density_and_servings": stats.spearmanr(reliable.nutrient_density_per_serving, 1 / reliable.servings, nan_policy="omit").statistic,
        "top": len(top),
        "top_protein": top.protein.median(),
        "rest_protein": rest.protein.median(),
        "top_servings": top.servings.median(),
        "rest_servings": rest.servings.median(),
        "top_25_main_dishes": int(best.main_dish.sum()),
        "top_10": best.name.head(10).tolist(),
    }


def filter_by_real_count(db):
    """What the filter "at least 10 ratings" did, where the full count is known."""
    known = db.sql("select shown, first_version from ratings where first_version is not null").df()
    names = ["1 to 9", "10 to 99", "100 to 999", "1,000 to 9,999", "10,000 and more"]
    known["real"] = pd.cut(known.first_version, [0, 9, 99, 999, 9999, np.inf], labels=names)
    known["removed"] = known.shown < 10
    return known.groupby("real", observed=True).removed.agg(recipes="size", removed="sum").reset_index().to_dict("records")


def effects(db):
    """How many stars does it cost to cook something quick, or something simple?"""
    main = db.sql("select *, minutes_of_waiting > 0 as waits from reliable where main_dish order by url").df()
    groups = {"quick": main.quick, "simple": main.simple, "both": main.quick & main.simple, "waits": main.waits}
    found = {name: difference(main[yes].stars, main[~yes].stars) for name, yes in groups.items()}

    # The same question with everything else held equal
    main["doublings"] = np.log2(main.minutes)
    main["fives"] = main.ingredients / 5
    model = smf.ols("stars ~ doublings + fives + waits", main).fit(cov_type="HC3")
    interval = model.conf_int()
    found["model"] = {name: {"stars": model.params[key], "low": interval[0][key], "high": interval[1][key]} for name, key in
                      (("twice the time", "doublings"), ("five more ingredients", "fives"), ("waiting", "waits[T.True]"))}
    found["model"]["explained"] = model.rsquared
    return found


def all_recipes_again(db):
    """The group's first two conclusions, with the repaired data."""
    every = db.sql("select * from reliable").df()
    cell = every[(every.minutes <= 15) & every.ingredients.between(11, 15)]
    spread = 1.96 * cell.stars.std() / len(cell) ** 0.5
    return {
        "r_time": stats.spearmanr(every.minutes, every.stars).statistic,
        "r_work": stats.spearmanr(every.minutes_of_work, every.stars).statistic,
        "r_ingredients": stats.spearmanr(every.ingredients, every.stars).statistic,
        "cell_recipes": len(cell),
        "cell_stars": cell.stars.mean(),
        "cell_low": cell.stars.mean() - spread,
        "cell_high": cell.stars.mean() + spread,
        "protein_quick": every[every.quick].protein.median(),
        "protein_other": every[~every.quick].protein.median(),
    }


def counted_by_hand(db):
    """How often is the number of ingredients right? 150 recipes were counted by hand to find out."""
    hand = pd.read_csv(ROOT / "tests" / "lines_counted_by_hand.csv")
    both = hand.merge(db.sql("select url, r.ingredients as text, l.lines as now from recipes r join ingredient_lines l using (url)").df(), on="url")
    return {"recipes": len(both), "right_now": int((both.now == both.lines).sum()), "right_in_group_project": int((both.text.map(count_ingredients) == both.lines).sum())}


def other_limits(db):
    """Does the answer depend on where I draw the lines? Try 144 combinations."""
    every = db.sql("select d.minutes, d.ingredients, d.calories, d.protein, r.stars, r.ratings from dishes d join ratings r using (url) where d.minutes > 0").df()
    found = []
    for quick, simple, ratings, protein in itertools.product((20, 30, 45), (7, 8, 10, 12), (10, 50, 100, 200), (15, 20, 25)):
        main = every[(every.ratings >= ratings) & every.calories.between(250, 1200) & (every.protein >= protein)]
        is_quick, is_simple = main.minutes <= quick, main.ingredients <= simple
        found.append({
            "minutes": quick, "ingredients": simple, "ratings": ratings, "protein": protein,
            "quick": main[is_quick].stars.mean() - main[~is_quick].stars.mean(),
            "simple": main[is_simple].stars.mean() - main[~is_simple].stars.mean(),
        })
    return found


def dinners(db):
    """Main dishes in 30 minutes with at most 10 ingredients, best first."""
    return db.sql("""
        select name, url, stars, fair_stars, ratings, shown, first_version is not null and popular as exact, popular, minutes, ingredients, protein, calories
        from reliable join (select url, first_version from ratings) using (url)
        where main_dish and quick and simple
        order by popular desc, stars desc, ratings desc, name""").df()


def rounded(value):
    if isinstance(value, dict):
        return {key: rounded(v) for key, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(v) for v in value]
    if isinstance(value, (float, np.floating)):
        return round(float(value), 4)
    return value.item() if isinstance(value, np.generic) else value


def analyse(db):
    shortlist = dinners(db)
    proven = shortlist[shortlist.popular]
    limits = other_limits(db)
    summary = rounded({
        "counts": counts(db),
        "before": before(db),
        "filter": filter_by_real_count(db),
        "again": all_recipes_again(db),
        "counted_by_hand": counted_by_hand(db),
        "effects": effects(db),
        "other_limits": {"tried": len(limits), **{f"{name}_{end}": pick(x[name] for x in limits) for name in ("quick", "simple") for end, pick in (("low", min), ("high", max))}},
        "dinners": {"quick_and_simple": len(shortlist), "proven": len(proven), "proven_that_we_removed": int((proven.shown < 10).sum())},
    })
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    columns = ["name", "url", "stars", "ratings", "exact", "minutes", "ingredients", "protein", "calories"]
    proven[columns].to_csv(RESULTS / "proven_dinners.csv", index=False, lineterminator="\n")
    return summary, limits
