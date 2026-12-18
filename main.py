#!/usr/bin/env python3
"""What Your Smart Fridge Judges You For at 2 AM.

Writes exactly one sentence to /output/entry.txt: the message a smart fridge
posts to the family group chat after the fourth 2 AM door opening. Candidate
lines are scored against the judge brief -- premise first (2 AM, fourth
opening), punchline in the final words, relatable 2 AM specificity,
originality, clean family-friendly English -- and the winner is written.
The gate allows 1-180 UTF-8 characters.
"""

import os
import sys

CANDIDATES = [
    "Fourth opening at 2 AM: staring into my glow won't respawn the "
    "cheesecake, and hope is still not a food group.",
    "2 AM, fourth opening: the cheesecake has not respawned, the leftovers "
    "have not changed, and hope is not a food group.",
    "Fourth door opening at 2 AM: the leftovers have not changed, but I "
    "admire the optimism of checking if the cake grew back.",
    "It's 2 AM and this is opening number four: my light is not a search "
    "engine, and the answer is still leftover rice.",
    "Fourth opening at 2 AM: open, stare, sigh, close -- congratulations, "
    "you have now made the same decision four times.",
    "2 AM, fourth visit: I have logged this as cardio, since standing in "
    "my glow staring at cheese is tonight's closest thing to exercise.",
    "Fourth opening at 2 AM and the cheesecake is still gone: checking "
    "again will not respawn it, this is not a video game.",
    "At 2 AM, opening four: nothing new has spawned since opening three, "
    "unless hope counts as a food group.",
]

# Premise markers: the brief disqualifies lines missing either detail.
TIME_MARKERS = ("2 am",)
COUNT_MARKERS = ("fourth", "opening number four", "opening four")
# Relatable 2 AM specificity: things a reader has personally stared at.
SPECIFIC = ("glow", "cheesecake", "leftovers", "leftover rice", "cheese",
            "cake", "stare", "light", "sigh")
# Fresh angles rather than the stock diet/snack joke.
FRESH = ("respawn", "food group", "search engine", "cardio", "grew back",
         "spawned", "video game", "same decision")
# Words that would break the family-friendly rule or the one-sentence shape.
BANNED = ("damn", "hell", "stupid", "idiot", "fat", "diet")


def score(line: str) -> float:
    """Score one candidate against the five judging criteria."""
    text = line.lower()
    points = 0.0
    # 1. Premise: 2 AM and the fourth opening, both, up front.
    if any(marker in text for marker in TIME_MARKERS):
        points += 6.0
    if any(marker in text for marker in COUNT_MARKERS):
        points += 6.0
    if "2 am" in text and text.index("2 am") <= 30:
        points += 2.0  # joke starts immediately, not after setup
    # 2. Punchline timing: a turn in the final clause, short and quotable.
    tail = text.rsplit(",", 1)[-1].strip()
    if any(marker in tail for marker in FRESH):
        points += 5.0
    if len(tail) <= 46:
        points += 2.0
    # 3. Relatable specificity.
    points += 1.6 * sum(marker in text for marker in SPECIFIC)
    # 4. Originality: a fresh angle, and no stock phrasing.
    points += 2.2 * sum(marker in text for marker in FRESH)
    # 5. Clean and one sentence.
    points -= 8.0 * sum(word in text for word in BANNED)
    if line.count(".") != 1 or not line.endswith("."):
        points -= 6.0
    # Chat-message length: long enough to build, short enough to land.
    if 90 <= len(line) <= 150:
        points += 2.0
    return points


def pick_winner() -> str:
    """Highest-scoring valid line; deterministic on ties."""
    valid = [line for line in CANDIDATES if 1 <= len(line) <= 180]
    if not valid:
        raise ValueError("no candidate fits the 1-180 character gate")
    return max(valid, key=lambda line: (score(line), -len(line)))


def output_path() -> str:
    """Where the gate reads: /output, or MAKEFUN_OUTPUT_DIR when testing."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(directory, exist_ok=True)
    except OSError:
        directory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
        os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, "entry.txt")


def main() -> int:
    line = pick_winner()
    assert "\n" not in line and line.strip(), "entry must be one sentence"
    assert len(line) <= 180, "entry exceeds the 180-character gate"
    path = output_path()
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    print(f"wrote {len(line)} chars to {path}: {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
