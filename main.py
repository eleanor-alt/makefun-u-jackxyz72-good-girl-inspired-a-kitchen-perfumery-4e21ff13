"""Good Girl, Inspired: a kitchen perfumery recipe entry.

Writes one short DIY recipe in grams using only the public Good Girl
notes, with beginner mixing and maceration steps, a curing time and
patch-test safety. Deterministic, standard library only.
"""

import os
import re
import sys

# Fragrance weights in grams. The 6.0 g concentrate is 20% of the
# 30.0 g batch: a bright floral heart (jasmine sambac + tuberose,
# 1.9 g), a coffee and cacao middle (1.3 g) and a sweet base of
# almond, tonka bean and vanilla (2.8 g).
WEIGHTS = {
    "almond": 0.8,
    "coffee": 0.6,
    "tuberose": 0.8,
    "jasmine sambac": 1.1,
    "tonka bean": 0.9,
    "cacao": 0.7,
    "vanilla": 1.1,
}
ALCOHOL_G = 24.0
BATCH_G = 30.0

ENTRY = (
    "Good Girl, Inspired (30.0 g, 20%)\n"
    "Weigh (0.1 g scale), skin-safe fragrance oils: almond 0.8 g, "
    "coffee 0.6 g, tuberose 0.8 g, jasmine sambac 1.1 g, tonka bean "
    "0.9 g, cacao 0.7 g, vanilla 1.1 g (6.0 g total) + perfumer's "
    "alcohol 24.0 g.\n"
    "Notes: jasmine sambac + tuberose = bright floral heart; coffee "
    "+ cacao = middle; almond, tonka bean, vanilla = sweet base. "
    "Coffee is least (it shouts); tuberose under jasmine keeps it "
    "bright.\n"
    "1) Tare a clean glass bottle. Add base first (vanilla, tonka "
    "bean, almond), then cacao, coffee, florals last. Swirl 1 "
    "minute.\n"
    "2) Add the alcohol slowly, cap, shake gently 30 seconds.\n"
    "3) Macerate 14 days in a cool, dark cupboard. Shake daily for 7 "
    "days, then leave still. Label it; if sharp, cure 7 more days.\n"
    "4) Rest 2 days, bottle in a clean dark spray bottle, test on a "
    "paper strip first.\n"
    "Safety: never use undiluted oils on skin. Patch-test a drop on "
    "your inner forearm, wait 24 hours; skip if it itches, burns or "
    "reddens. Keep from eyes, broken skin, flames."
)

NOTES = (
    "almond",
    "coffee",
    "tuberose",
    "jasmine sambac",
    "tonka bean",
    "cacao",
    "vanilla",
)


def validate(text):
    # Gate: UTF-8 text of 1 to 1000 characters, not only white space.
    assert isinstance(text, str), "entry must be text"
    text.encode("utf-8")  # raises if not encodable as UTF-8
    assert 1 <= len(text) <= 1000, f"entry must be 1-1000 characters, got {len(text)}"
    assert text.strip() != "", "entry must not be only white space"
    # Brief: only the seven public notes, each with a stated weight.
    lowered = text.lower()
    for note in NOTES:
        assert note in lowered, f"missing note: {note}"
        assert f"{note} {WEIGHTS[note]:.1f} g" in lowered, (
            f"stated weight mismatch: {note}"
        )
    # Brief: grams are proportionate, add up exactly and are weighable
    # on a 0.1 g kitchen scale.
    assert abs(sum(WEIGHTS.values()) - 6.0) < 1e-9, "concentrate must total 6.0 g"
    assert abs(sum(WEIGHTS.values()) + ALCOHOL_G - BATCH_G) < 1e-9, (
        "batch must total 30.0 g"
    )
    assert f"perfumer's alcohol {ALCOHOL_G:.1f} g" in lowered, "alcohol weight mismatch"
    for note, grams in WEIGHTS.items():
        assert abs(grams * 10 - round(grams * 10)) < 1e-9, (
            f"unmeasurable weight: {note}"
        )
    # Brief: note accuracy. The floral heart outweighs the coffee and
    # cacao middle, the sweet base is the largest share, and coffee --
    # the strongest note -- is the smallest weight.
    heart = WEIGHTS["jasmine sambac"] + WEIGHTS["tuberose"]
    middle = WEIGHTS["coffee"] + WEIGHTS["cacao"]
    base = WEIGHTS["almond"] + WEIGHTS["tonka bean"] + WEIGHTS["vanilla"]
    assert heart > middle, "floral heart must outweigh the middle"
    assert base > heart > middle, "base must be the largest share"
    assert WEIGHTS["coffee"] == min(WEIGHTS.values()), "coffee must be smallest"
    assert WEIGHTS["tuberose"] < WEIGHTS["jasmine sambac"], (
        "tuberose must sit under the jasmine"
    )
    # Brief: no notes invented outside the public list.
    for stray in (
        "rose",
        "citrus",
        "lemon",
        "bergamot",
        "musk",
        "sandalwood",
        "cedar",
        "patchouli",
        "lavender",
        "orange",
        "pear",
    ):
        assert not re.search(rf"\b{stray}\b", lowered), (
            f"note outside the public list: {stray}"
        )
    # Brief: mixing and maceration steps, a curing time, patch-test safety.
    assert "macerate" in lowered, "recipe must state maceration"
    assert "cool, dark" in lowered, "recipe must say how to store it"
    assert "14 days" in lowered, "recipe must state a curing time"
    assert "patch-test" in lowered, "recipe must cover patch-test safety"
    assert "24 hours" in lowered, "patch test must state a wait time"
    assert "undiluted" in lowered, "recipe must warn against undiluted oils"
    last_line = text.strip().splitlines()[-1].lower()
    assert "inner forearm" in last_line, "recipe must end with the patch test"


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.txt")
    if os.environ.get("ENTRY_OUTPUT"):
        return os.environ["ENTRY_OUTPUT"]
    return "/output/entry.txt"


def main():
    validate(ENTRY)
    out = output_path()
    try:
        parent = os.path.dirname(os.path.abspath(out))
        os.makedirs(parent, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(ENTRY)
    except OSError:
        fallback = os.path.join(os.getcwd(), "entry.txt")
        with open(fallback, "w", encoding="utf-8", newline="\n") as f:
            f.write(ENTRY)
        out = fallback
    print(f"wrote {out}: {len(ENTRY)} characters")
    print(
        f"concentrate {sum(WEIGHTS.values()):.1f} g + alcohol "
        f"{ALCOHOL_G:.1f} g = {sum(WEIGHTS.values()) + ALCOHOL_G:.1f} g"
    )


if __name__ == "__main__":
    sys.exit(main())
