"""Is the ingredient text split into the right lines?"""

import pytest

from analysis import counted_by_hand
from ingredients import food_words, ingredient_lines


@pytest.fixture(scope="module")
def foods(db):
    return food_words(db.sql("select ingredients from recipes where ingredients is not null").df().ingredients)


@pytest.mark.parametrize("lines", [
    ["1 cup butter, softened"],
    ["1 onion, peeled, chopped", "2 eggs"],
    ["1 cup flour", "salt and pepper to taste"],
    ["2 pounds skinless, boneless chicken breasts", "1 lemon, juiced"],
    ["1 (8 ounce) package cream cheese, softened", "1 cup sugar, divided"],
    ["1 steak, 1 inch thick", "1 clove garlic, minced"],
    ["2 potatoes, cut into 1/2-inch slices", "cooking spray"],
    ["½ cup milk, or as needed", "1 egg, beaten"],
    ["1 pound shrimp, peeled and deveined, tails removed", "2 tablespoons oil"],
    ["4 (6 ounce, skin-on) salmon fillets", "1 pinch salt"],
])
def test_puts_remarks_with_their_ingredient(foods, lines):
    assert ingredient_lines(", ".join(lines), foods) == lines


def test_is_right_for_147_of_150_recipes_counted_by_hand(db):
    assert counted_by_hand(db) == {"recipes": 150, "right_now": 147, "right_in_group_project": 41}
