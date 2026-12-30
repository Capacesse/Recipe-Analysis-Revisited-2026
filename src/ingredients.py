"""Turn the ingredient text of a recipe back into its lines.

The data joins all lines with commas, but many lines contain commas themselves: "1 onion, peeled, chopped, 2 eggs" is two lines, not four.

- A piece that starts with a number is a new line.
- A piece without a number is a new line only if it names a food ("salt to taste") and is not a remark ("peeled").
"""

import collections
import re

FRACTIONS = "¼½¾⅓⅔⅛⅜⅝⅞⅙⅚⅕⅖⅗⅘⅐⅑⅒"
WORD = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")
STARTS_WITH_NUMBER = re.compile(rf"^\s*[\d{FRACTIONS}]")

# "1/2-inch thick" starts with a number, but only describes the line before
SIZE = re.compile(rf"^\s*[\d{FRACTIONS}⁄/ .-]+\s*-?\s*(?:inch|inches|cm)\b[- ]*(?:thick|long|wide|dice|pieces|cubes|slices|strips)?(?:\s*\(optional\))?$", re.I)

# Remarks can be recognised by how they start ("or to taste") or by what was done ("stems removed")
REMARK_START = re.compile(
    r"^(?:(?:or|plus|and|and/or|with|without|at|in|on|for|if|such as|like|as|to|from|into|about|each|not|then|preferably|optional|approximately|cut|more|well|very|any"
    r"|room temperature|packed|tied|wrapped|soaked|prepared|cooked according)\b|\(|e\.g\.|i\.e\.)",
    re.I,
)
REMARK_INSIDE = re.compile(
    r"\b(?:removed|reserved|discarded|trimmed|stripped|separated|attached|directions|instructions|intact|overnight|temperature|scooped|parts? only"
    r"|cut (?:in|into|off|from|crosswise|lengthwise|up)|cored|pitted|peeled|seeded|deveined|drained|split|torn|broken|halved|quartered|flaked|crumbled|squeezed|pounded"
    r"|picked over|patted|kernels)\b",
    re.I,
)

# "2 pounds skinless" is not finished: "boneless chicken breasts" still belongs to it
UNFINISHED = re.compile(
    r"\b(?:skinless|boneless|bone-in|bone in|skin-on|skin on|peeled|unpeeled|cubed|chopped|sliced|diced|shredded|pitted|shelled|cleaned|deveined|roasted|toasted|smoked|cooked|uncooked|raw|frozen"
    r"|red|green|yellow|orange|white|black|dark|light|small|medium|large|thin|thick|whole|fresh|ripe|firm|dry|warm|cold|hot|sweet|tart|crisp|creamy|crunchy|plain|natural|lean|extra-lean"
    r"|low-sodium|low sodium|reduced-sodium|fat-free|low-fat|unsalted|unsweetened|seedless|ounces?|pounds?|cups?|tablespoons?|teaspoons?|packages?|cans?)$",
    re.I,
)
ALWAYS_A_LINE = re.compile(r"to taste|spray|^salt|^water|^ice", re.I)

# Words that say nothing about the food itself
NO_FOOD = set(
    """inch inches piece pieces half halves slice slices cube cubes strip strips chunk chunks wedge wedges ring rings round rounds size sized bite thick thin long wide large small medium whole fresh dry dried
    frozen cooked uncooked raw warm cold hot soft softened melted chopped minced diced sliced shredded grated crushed ground divided beaten taste needed optional garnish serving servings topping toppings
    leaves leaf stalk stalks clove cloves head heads sprig sprigs stems stem seeds seed tops top ends end skin bone bones shell shells parts part package packages can cans jar jars bottle bag bags box container
    containers cup cups tablespoon tablespoons teaspoon teaspoons pound pounds ounce ounces quart pint color colors colored flavor more less desired purpose all-purpose extra virgin white black red green yellow
    orange brown light dark liquid juice juices kernels cob center centers meat only bunch sheets sheet mix and as in into with the plus a an of or for from finely freshly thinly quarters packet packets choice
    temperature base blend mixture coating balls caps discs bar bars tail tails neck tip tips stick sticks squares segments spears threads twists pod pods boneless skinless bone-in skin-on low-fat fat-free food
    tm tender hearts petals chunky such natural""".split()
)


def pieces(text):
    """Split at the commas that are not inside brackets."""
    found, depth, current = [], 0, ""
    for character in text:
        if character in "([":
            depth += 1
        elif character in ")]" and depth:
            depth -= 1
        if character == "," and depth == 0:
            found.append(current.strip())
            current = ""
        else:
            current += character
    return [piece for piece in found + [current.strip()] if piece]


def food_words(texts, at_least=5):
    """The words that end the name of an ingredient somewhere in the data, such as "pepper" or "spray"."""
    count = collections.Counter()
    for text in texts:
        for piece in pieces(text):
            if STARTS_WITH_NUMBER.match(piece):
                name = re.sub(r"\(.*?\)|\bfor \w+.*| - .*|\bto taste.*|\bor .*", " ", piece.lower())
                words = [word for word in WORD.findall(name) if _could_be_food(word)]
                if words:
                    count[words[-1]] += 1
    return {word for word, times in count.items() if times >= at_least}


def _could_be_food(word):
    # "chopped" and "drained" say what was done, "bread" and "flaxseed" are food
    done = word.endswith("ed") and not word.endswith(("bread", "seed", "weed"))
    return word not in NO_FOOD and not done and not set(word) & set(FRACTIONS)


def _names_a_food(piece, foods):
    words = WORD.findall(re.sub(r"\(.*?\)", " ", piece.lower()))
    return any(word in foods or word.rstrip("s") in foods for word in words if word not in NO_FOOD)


def _is_unfinished(line):
    if len(line) > 1 or not STARTS_WITH_NUMBER.match(line[0]):
        return False
    start = re.sub(r"\(.*?\)", "", line[0]).strip()
    return bool(UNFINISHED.search(start)) and len(WORD.findall(line[0])) <= 4


def ingredient_lines(text, foods):
    """The ingredient lines of one recipe, each together with its remarks."""
    lines = []
    for piece in pieces(text):
        if not lines:
            new = True
        elif SIZE.match(piece):
            new = False
        elif STARTS_WITH_NUMBER.match(piece):
            new = True
        elif REMARK_START.match(piece) or REMARK_INSIDE.search(piece):
            new = False
        elif _is_unfinished(lines[-1]) and not ALWAYS_A_LINE.search(piece):
            new = False
        else:
            new = _names_a_food(piece, foods)
        if new:
            lines.append([piece])
        else:
            lines[-1].append(piece)
    return [", ".join(line) for line in lines]
