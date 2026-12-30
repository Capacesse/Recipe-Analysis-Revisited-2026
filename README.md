# Quick, simple and good? A second look at our recipe analysis

[![Tests](https://github.com/Capacesse/Recipe-Analysis-Revisited-2026/actions/workflows/tests.yml/badge.svg)](https://github.com/Capacesse/Recipe-Analysis-Revisited-2026/actions/workflows/tests.yml)

In April 2026, five of us analysed 14,000 recipes from Allrecipes for a data course at NUS. Our question was which recipes are rated highly, and also quick, simple and nutritious? In December, I went back to [that project](https://github.com/Capacesse/NUS-Allrecipes-DataAnalysis-2026), checked every step and answered the question again.

**[Open the page](https://capacesse.github.io/Recipe-Analysis-Revisited-2026/)** to see the story and to search 2,682 main dishes.

## In short

- **Our filter threw out the most popular recipes.** The data stores 6,002 ratings as 6, and we removed everything below 10.
- **Three of our seven conclusions held.** The other four came from mistakes in the data or in our reasoning.
- **A quick dinner is rated just as well as a slow one.** With at most 10 ingredients, the difference is smaller than the smallest step that the website shows.

## What was lacking, and what I changed

| In the group project                                                                                                                                           | What it did                                                                                     | Now                                                                                         |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| **Cut counts.** From 1,000 up, the data only keeps the thousands. Our report mentioned it, but we didn't see what it does to our filter "at least 10 ratings". | It removed 626 of our 635 recipes with 1,000 ratings or more                                    | Two rules find the wrong counts, and an older version of the data has many of the real ones |
| **Ingredients split at every comma.** "1 cup butter, softened" became two ingredients.                                                                         | The number was right in 41 of 150 recipes that were counted by hand                             | A reader that knows remarks from ingredients: right in 147 of 150                           |
| **Total time taken for work.** Our report said that it leaves out waiting. It doesn't.                                                                         | 37% of the recipes include waiting. Homemade wine takes 5 minutes of work and 42 days in total. | Work and waiting are separate                                                               |
| **"Nutrient density per serving".** The values were already per serving, and we divided them by the servings again.                                            | A recipe for two looked healthier than the same recipe for eight                                | Calories and protein per serving, and no claim about health                                 |
| **Recipes dropped without a message.** We only took the country from the second file, so recipes that are only in there looked incomplete.                     | 1,163 recipes were lost                                                                         | Both files are put together, and a check counts the recipes                                 |
| **A score for everything.** It rewarded speed and few ingredients too much.                                                                                    | Its top 25 had one main dish. White wine spritzer came first.                                   | Main dishes only, sorted by their rating                                                    |
| **Numbers typed by hand.**                                                                                                                                     | Three numbers in the text differ from the output above them                                     | Tests compare this README and the page with the results                                     |

## What became of our conclusions

| We said                                                                                                                       | Checked again                                                                                                                              |
| ----------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Time has nothing to do with the rating.                                                                                       | **Held.**                                                                                                                                  |
| Ratings rise with the number of ingredients, but only a little. This was the message of the heat map, my part of the project. | **Held.** For main dishes, five more ingredients come with 0.05 more stars.                                                                |
| Recipes that take a medium time get the most ratings.                                                                         | **Held,** but the lead is small. With repaired counts, they have 222 ratings on average, against 189 to 205 in the other groups.           |
| Shorter recipes are rated higher.                                                                                             | **Fell.** We read this from a chart with many dots in one corner. Many dots only mean many recipes, and our own correlation was r = 0.006. |
| The best group takes 15 minutes at most and has 11 to 15 ingredients.                                                         | **Fell.** Only 20 of its 68 recipes really have 11 to 15 ingredients. Counted properly, the group has 33 recipes, too few to tell.         |
| Quick and simple recipes are nutritious, too.                                                                                 | **Fell.** Our top recipes typically have 4 g of protein per serving, all others 9 g.                                                       |
| Our score finds the recipes that are worth cooking.                                                                           | **Fell,** unless you want a drink.                                                                                                         |

## Where the wrong counts come from

Allrecipes writes 6,002 with a comma. The author's first version of the data, from 28 July 2025, still says 6002. Three days later, he updated the file to fill in missing ratings, and since then it says 6. Everything after the comma is gone, in all 354 counts that can be compared.

[TidyTuesday's description](https://github.com/rfordatascience/tidytuesday/tree/main/data/2025/2025-09-16) of the data warns about it. We had read that and put it in our report as a limitation. What we didn't do was ask which of our steps it touches.

## How the wrong counts were found

There was a clue in our own table: its highest count was 997, on a site where a lasagna has more than 20,000 ratings.

People give whole stars, so not every average is possible. Six ratings can give 4.5 or 4.7, but never 4.6. That is what the data says about Chicken Marsala, so its count must be wrong. Psychologists find errors in papers in the same way, with the GRIM test. A second rule helps: if a recipe has more written reviews than ratings, its count is wrong as well.

Are these rules any good? The [first version of the data](https://github.com/owlzyseyes/tastyR/tree/dca6c11ac1aab0602ff5485dd2113f60433c94af/data-raw) has the full count of 7,211 recipes. The rules find 306 of the 354 cut counts there, with no false alarm among the other 6,857. Outside of that version, they find another 292 recipes.

![What the filter did, by real number of ratings: 1 to 9 removed as planned, 10 to 999 kept, 1,000 to 9,999 removed by mistake, 10,000 and more kept](docs/filter.png)

## The question, answered again

Now with 2,682 main dishes. Each has at least 10 ratings, by the real count.

![Quick: no difference. Simple: 0.06 stars less. Quick and simple: no clear difference. With waiting time: 0.07 stars more. All are smaller than 0.1 stars.](docs/effects.png)

- **Quick** (30 minutes at most) makes no measurable difference.
- **Simple** (10 ingredients at most) comes with 0.06 fewer stars. The website shows steps of 0.1 (tinted).
- **Waiting,** such as marinating, comes with 0.07 more stars. That is a difference between recipes, not proof that waiting improves them.

It doesn't depend on where I drew the lines: with 144 other combinations of limits, speed and simplicity never made a difference of 0.1 stars. And there is much more to a good recipe. Time, ingredients and waiting together explain 4% of the differences in rating.

### Ten dinners to start with

Quick, simple, and with 1,000 ratings or more:

| Dinner                                                                                                  | Stars | Ratings | Minutes | Ingredients |
| ------------------------------------------------------------------------------------------------------- | ----- | ------- | ------- | ----------- |
| [To Die For Fettuccine Alfredo](https://www.allrecipes.com/recipe/23431/to-die-for-fettuccine-alfredo/) | 4.7   | 2,311   | 30      | 7           |
| [Chicken Marsala](https://www.allrecipes.com/recipe/8887/chicken-marsala/)                              | 4.6   | 6,002   | 30      | 10          |
| [Chicken Milano](https://www.allrecipes.com/recipe/19304/chicken-milano/)                               | 4.6   | 2,000+  | 30      | 10          |
| [Creamy Pesto Shrimp](https://www.allrecipes.com/recipe/11808/creamy-pesto-shrimp/)                     | 4.6   | 1,473   | 30      | 7           |
| [Easy French Dip Sandwiches](https://www.allrecipes.com/recipe/136476/easy-french-dip-sandwiches/)      | 4.6   | 1,103   | 15      | 5           |
| [Baked Haddock](https://www.allrecipes.com/recipe/100195/baked-haddock/)                                | 4.6   | 1,099   | 25      | 7           |
| [Chinese Pepper Steak](https://www.allrecipes.com/recipe/172704/chinese-pepper-steak/)                  | 4.6   | 1,070   | 30      | 9           |
| [Creamy Herbed Pork Chops](https://www.allrecipes.com/recipe/235432/creamy-herbed-pork-chops/)          | 4.6   | 1,024   | 30      | 8           |
| [Baked Salmon Fillets Dijon](https://www.allrecipes.com/recipe/22538/baked-salmon-fillets-dijon/)       | 4.6   | 1,000+  | 25      | 5           |
| [Shrimp Scampi](https://www.allrecipes.com/recipe/19508/shrimp-scampi/)                                 | 4.6   | 1,000+  | 30      | 9           |

There are 20 dinners like these, all in [results/proven_dinners.csv](results/proven_dinners.csv). Our filter had removed every one of them.

## Checks and tests

Every build ends with nine checks in SQL, such as "no recipe is lost" and "every average is possible with its number of ratings". If one fails, nothing is saved.

The tests go further:

- **They test the checks.** For each of the nine, a test plants a fault in the data and expects the check to find it.
- **They calculate things twice.** For example, the rule for impossible averages is compared with trying out every possible sum of stars.
- **They keep the old version honest.** Our group's steps are still in the code, unchanged, and must give the numbers in our notebook.
- **They read the text.** If a number in this README or on the page no longer fits the results, a test fails.

## Run it

Needs Python 3.12 or later. The first run downloads the data (14 MB).

```bash
pip install -r requirements.txt
python run.py   # build the tables, the results, the charts and the page
pytest
```

| Path                   | What it is                                                       |
| ---------------------- | ---------------------------------------------------------------- |
| `sql`                  | The steps from the raw files to the tables, in order, for DuckDB |
| `sql/checks`           | The nine checks                                                  |
| `src/ingredients.py`   | Turns the ingredient text back into lines                        |
| `src/group_version.py` | The steps of the group project, unchanged                        |
| `src/analysis.py`      | The comparisons and the statistics                               |
| `src/page.html`        | The page, before the numbers are filled in                       |
| `results`              | All numbers, and the 20 dinners                                  |
| `docs`                 | The finished page and the charts                                 |

## Limits

- **Some counts are still wrong.** Where the real counts are known, the rules find 86% of the cut ones. If that is true everywhere, about 46 wrong counts are still in the data.
- **Some counts are only minimums.** Without the first version, 2 thousand can mean anything from 2,000 to 2,999. The table marks these with a plus.
- **"Main dish" is a rule of thumb:** 250 to 1,200 kcal and at least 20 g of protein per serving, without obvious exceptions such as shakes. In a sample of 120, that was right for 117.
- **Ratings are not taste.** Nine in ten recipes have more than 4 stars, and people rate what they chose to cook.
- **The recipes are from July 2025.** Ratings have changed since then.

## Data and licences

The data comes from [tastyR](https://github.com/owlzyseyes/tastyR) by Brian Mubia (CC0). He collected it from Allrecipes in July 2025, and [TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/main/data/2025/2025-09-16) published it. This project is not connected with Allrecipes.

The fonts on the page, Zilla Slab and Kalam, are under the [SIL Open Font License](src/fonts/OFL.txt).

## Credits

The group project was by Sheryl, Jamie, Sanjana, Roy and me. The mistakes were ours together.

The second look was my idea. Claude aided me with checking the analysis.
