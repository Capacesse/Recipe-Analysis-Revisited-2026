"""Do everything: get the data, repair it, answer the question, draw the charts and build the page."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from analysis import analyse  # noqa: E402
from build import build  # noqa: E402
from charts import draw  # noqa: E402
from page import write_page  # noqa: E402

if __name__ == "__main__":
    print("Building the tables and running the checks ...")
    db = build()
    summary, _ = analyse(db)
    draw(summary)
    write_page(db, summary)
    counts, before = summary["counts"], summary["before"]
    print(f"{counts['recipes']:,} recipes, {counts['popular']} of them with 1,000 ratings or more. The group's filter removed {before['popular_removed']} of its {before['popular']}.")
    print("Done. The numbers are in results/, the page is docs/index.html.")
