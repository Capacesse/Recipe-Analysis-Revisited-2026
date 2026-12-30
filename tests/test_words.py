"""Do the README and the page say what the results say?"""

import csv
import re

import pytest
from conftest import ROOT

from page import write_page

README = (ROOT / "README.md").read_text(encoding="utf-8")
# Without links, bold marks and line breaks
PLAIN = re.sub(r"\s+", " ", re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", README).replace("**", ""))


def sentences(s):
    counts, before, effects, again = s["counts"], s["before"], s["effects"], s["again"]
    hand, limits, dinners = s["counted_by_hand"], s["other_limits"], s["dinners"]
    times = {name: group["real"] for name, group in before["ratings_by_time"].items()}
    others = [real for name, real in times.items() if name != "medium"]
    return [
        f"removed {before['popular_removed']} of our {before['popular']} recipes with 1,000 ratings or more",
        f"its highest count was {before['highest_count']}",
        f"in all {counts['known_popular']} counts that can be compared",
        f"right in {hand['right_in_group_project']} of {hand['recipes']} recipes",
        f"right in {hand['right_now']} of {hand['recipes']}",
        f"{counts['with_waiting_share']:.0%} of the recipes include waiting",
        f"{counts['only_in_second_file']:,} recipes were lost",
        f"r = {before['r_time']:.3f}",
        f"five more ingredients come with {effects['model']['five more ingredients']['stars']:.2f} more stars",
        f"{times['medium']:.0f} ratings on average, against {min(others):.0f} to {max(others):.0f}",
        f"Only {before['cell_really_11_to_15']} of its {before['cell_recipes']} recipes really have 11 to 15 ingredients",
        f"{again['cell_recipes']} recipes, too few to tell",
        f"{before['top_protein']:.0f} g of protein per serving, all others {before['rest_protein']:.0f} g",
        f"the full count of {counts['known']:,} recipes",
        f"find {counts['found_by_rules']} of the {counts['known_popular']} cut counts",
        f"no false alarm among the other {counts['known'] - counts['known_popular']:,}",
        f"another {counts['found_elsewhere']} recipes",
        f"about {counts['probably_still_wrong']} wrong counts",
        f"{counts['main_dishes']:,} main dishes",
        f"{-effects['simple']['stars']:.2f} fewer stars",
        f"{effects['waits']['stars']:.2f} more stars",
        f"{limits['tried']} other combinations",
        f"explain {effects['model']['explained']:.0%} of the differences",
        f"{dinners['proven']} dinners",
    ]


def test_numbers_in_the_readme(summary):
    missing = [sentence for sentence in sentences(summary) if sentence not in PLAIN]
    assert missing == []


def test_no_effect_reaches_a_tenth_of_a_star(summary):
    """The README says so for speed and simplicity, with the main limits and with all others."""
    ends = [summary["effects"][name][end] for name in ("quick", "simple", "both") for end in ("low", "high")]
    ends += [summary["other_limits"][f"{name}_{end}"] for name in ("quick", "simple") for end in ("low", "high")]
    assert max(map(abs, ends)) < 0.1


def test_dinners_in_the_readme():
    with open(ROOT / "results" / "proven_dinners.csv", encoding="utf-8", newline="") as file:
        dinners = list(csv.DictReader(file))
    rows = re.findall(r"^\| \[(.+?)\]\((.+?)\) *\| ([\d.]+) *\| ([\d,]+)(\+?) *\| (\d+) *\| (\d+) *\|$", README, re.M)
    expected = [(d["name"], d["url"], d["stars"], f"{int(d['ratings']):,}", "" if d["exact"] == "True" else "+", d["minutes"], d["ingredients"]) for d in dinners[:10]]
    assert rows == expected


def test_page_is_up_to_date(db, summary, tmp_path, monkeypatch):
    saved = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    text = write_page(db, summary)
    assert (ROOT / "docs" / "index.html").read_text(encoding="utf-8") == saved
    assert "{{" not in text and "nan" not in text


@pytest.mark.parametrize("path", re.findall(r"^\| `([^`]+)`", README, re.M))
def test_files_in_the_readme_exist(path):
    assert (ROOT / path).exists()
