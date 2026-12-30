"""The steps of the group project, exactly as in our notebook, so that before and after can be compared.

Copied from cells 12, 16, 18, 20, 34 and 45 of main_project.ipynb. Nothing is corrected here.
"""

import numpy as np
import pandas as pd
from scipy import stats

TIMES = ["<15 mins", "15-30 mins", "30-60 mins", "1-2 hours", "2+ hours"]
INGREDIENTS = ["1-5", "6-10", "11-15", "16+"]


def count_ingredients(s):
    if pd.isna(s) or str(s).strip() == "":
        return 0
    # fmt: off
    noise_list = ["cup", "cups", "tablespoon", "tablespoons", "teaspoon", "teaspoons",
        "pound", "pounds", "ounce", "ounces", "gram", "grams", "ml", "beaten", "divided", "fresh"
        "chopped", "minced", "sliced", "diced", "crushed", "mashed", "clove", "cloves", "pinch", "ripe"
        "dried", "fresh", "to", "taste", "as", "needed", "large", "small", "medium", "all-purpose",
        "packed", "shredded", "optional", "more", "less", "than", "or", 'can', 'packaged'
    ]
    # fmt: on
    raw_lines = str(s).split(",")
    distinct_ingredients = set()
    for line in raw_lines:
        clean = line.lower()
        clean = "".join([char for char in clean if not char.isdigit()])
        for char in ".,()!":
            clean = clean.replace(char, " ")
        words = clean.split()
        filtered_words = [word for word in words if word not in noise_list]
        clean_name = " ".join(filtered_words).strip()
        if len(clean_name) > 2:
            distinct_ingredients.add(clean_name)
    return len(distinct_ingredients)


def group_version(all_recipes, cuisines):
    """All cleaned recipes (13,104), and those that the group called reliable (8,518)."""
    df = pd.merge(all_recipes, cuisines[["url", "country"]].rename(columns={"country": "cuisine"}), on="url", how="outer")
    df = df.dropna(subset=["name", "avg_rating", "ingredients", "prep_time", "cook_time", "total_time"])
    df = df[df["total_time"] > 0].copy()
    df["n_ingredient_lines"] = df["ingredients"].apply(count_ingredients)
    df["nutrient_density"] = ((df["protein"] * 4) + (df["fat"] * 9)) / df["calories"]
    df["nutrient_density_per_serving"] = df["nutrient_density"] / df["servings"]

    reliable = df[df["total_ratings"] >= 10].copy()
    z_rating = stats.zscore(reliable["avg_rating"])
    z_ingredients = stats.zscore(reliable["n_ingredient_lines"])
    z_log_time = stats.zscore(np.log1p(reliable["total_time"]))
    reliable["ultimate_score"] = z_rating - (z_log_time + z_ingredients)
    reliable["is_top_actionable"] = reliable["ultimate_score"] >= reliable["ultimate_score"].quantile(0.9)
    reliable["time_bucket"] = pd.cut(reliable["total_time"], bins=[0, 15, 30, 60, 120, np.inf], labels=TIMES)
    reliable["ingredient_bucket"] = pd.cut(reliable["n_ingredient_lines"], bins=[0, 5, 10, 15, np.inf], labels=INGREDIENTS)
    return df, reliable
