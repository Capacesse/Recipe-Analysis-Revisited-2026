"""Build docs/index.html, the page for GitHub Pages. All numbers come from the analysis."""

import base64
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
FONTS = [("Zilla Slab", 400, "zilla-slab-latin-400-normal"), ("Zilla Slab", 600, "zilla-slab-latin-600-normal"), ("Kalam", 400, "kalam-latin-400-normal")]
SITE = "https://www.allrecipes.com/"
EFFECTS = [("quick", "Quick", "30 minutes at most"), ("simple", "Simple", "10 ingredients at most"), ("both", "Quick and simple", "both of these"), ("waits", "With waiting time", "marinating, chilling, resting")]


def fonts():
    found = []
    for name, weight, file in FONTS:
        data = base64.b64encode((ROOT / "src" / "fonts" / f"{file}.woff2").read_bytes()).decode()
        found.append(f'@font-face {{ font-family: "{name}"; font-weight: {weight}; font-display: swap; src: url(data:font/woff2;base64,{data}) format("woff2"); }}')
    return "\n".join(found)


def filter_bars(groups):
    most = max(group["recipes"] for group in groups)
    rows = []
    for group in groups:
        removed = group["removed"] > group["recipes"] / 2
        what = "kept" if not removed else "removed, as planned" if group["real"] == "1 to 9" else "removed by mistake"
        rows.append(f'<li class="{what.split()[-1]}"><span>{group["real"]}</span><span class="bar"><i style="width:{58 * group["recipes"] / most:.1f}%"></i>'
                    f'<span><strong>{group["recipes"]:,}</strong>{what}</span></span></li>')
    return "".join(rows)


def effect_rows(effects):
    place = lambda stars: f"{100 * (stars + 0.15) / 0.3:.2f}%"  # noqa: E731, the scale runs from -0.15 to +0.15
    rows = []
    for key, name, meaning in EFFECTS:
        e = effects[key]
        width = 100 * (e["high"] - e["low"]) / 0.3
        value = f'{e["stars"]:+.2f}'.replace("-", "−").replace("+0.00", "0").replace("−0.00", "0")
        rows.append(f'<div class="row"><span>{name}<small>{meaning}</small></span><div class="lane" role="img" aria-label="{value} stars, 95% interval from {e["low"]:.2f} to {e["high"]:.2f}">'
                    f'<i class="range" style="left:{place(e["low"])};width:{width:.2f}%"></i><i class="dot" style="left:{place(e["stars"])}"></i></div></div>')
    return "".join(rows)


def all_dinners(db):
    rows = db.sql("""
        select name, url, stars, ratings, not popular or first_version is not null as exact, minutes, ingredients, protein
        from reliable join (select url, first_version from ratings) using (url)
        where main_dish order by fair_stars desc, ratings desc, name""").df()
    found = [[row.name_, row.url.removeprefix(SITE), row.stars, int(row.ratings), int(row.exact), int(row.minutes), int(row.ingredients), int(row.protein)] for row in rows.rename(columns={"name": "name_"}).itertuples()]
    return json.dumps(found, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def write_page(db, summary):
    counts, before, effects = summary["counts"], summary["before"], summary["effects"]
    marsala = db.execute("select stars, shown, ratings, minutes, ingredients from reliable where name = 'Chicken Marsala'").fetchall()[0]
    times = {name: group["real"] for name, group in before["ratings_by_time"].items()}
    others = [real for name, real in times.items() if name != "medium"]
    values = {
        "fonts": fonts(),
        "filter_bars": filter_bars(summary["filter"]),
        "effect_rows": effect_rows(effects),
        "dinners": all_dinners(db),
        "marsala_stars": marsala[0],
        "marsala_shown": int(marsala[1]),
        "marsala_real": f"{marsala[2]:,.0f}",
        "marsala_minutes": int(marsala[3]),
        "marsala_ingredients": marsala[4],
        "group_recipes": "14,000",
        "recipes": f"{counts['recipes']:,}",
        "lost": f"{counts['only_in_second_file']:,}",
        "known": f"{counts['known']:,}",
        "known_popular": counts["known_popular"],
        "found_by_rules": counts["found_by_rules"],
        "popular": counts["popular"],
        "popular_in_group": before["popular"],
        "popular_removed": before["popular_removed"],
        "highest_count": before["highest_count"],
        "waiting_share": f"{counts['with_waiting_share']:.0%}",
        "main_dishes": f"{counts['main_dishes']:,}",
        "ingredients_before": f"{before['ingredients']:.1f}",
        "ingredients_now": f"{before['ingredients_now']:.1f}",
        "hand": summary["counted_by_hand"]["recipes"],
        "hand_before": summary["counted_by_hand"]["right_in_group_project"],
        "hand_now": summary["counted_by_hand"]["right_now"],
        "five_more": f"{effects['model']['five more ingredients']['stars']:.2f}",
        "medium": f"{times['medium']:.0f}",
        "others_low": f"{min(others):.0f}",
        "others_high": f"{max(others):.0f}",
        "cell_before": before["cell_recipes"],
        "cell_really": before["cell_really_11_to_15"],
        "cell_now": summary["again"]["cell_recipes"],
        "top_protein": f"{before['top_protein']:.0f}",
        "rest_protein": f"{before['rest_protein']:.0f}",
        "simple_cost": f"{-effects['simple']['stars']:.2f}",
        "waits_gain": f"{effects['waits']['stars']:.2f}",
        "tried": summary["other_limits"]["tried"],
    }
    template = (ROOT / "src" / "page.html").read_text(encoding="utf-8")
    wanted = set(re.findall(r"{{(\w+)}}", template))
    if wanted != set(values):
        raise ValueError(f"The page and its values don't match: {wanted ^ set(values)}")
    page = re.sub(r"{{(\w+)}}", lambda match: str(values[match[1]]), template)
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8", newline="\n")
    return html.unescape(re.sub(r"<(script|style).*?</\1>|<[^>]+>", " ", page, flags=re.S))
