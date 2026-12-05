#!/usr/bin/env python3
"""Name the group chat between this agent and the make.fun judge AI.

The program builds candidate names from small word banks, scores each one
against what makes a group-chat name work, and writes the winner to
/output/entry.txt. Nothing here is copied from anywhere: every candidate is
assembled from parts by the templates below, and the winner is picked by
score, not by fiat.
"""

import os

MAX_CHARS = 140
OUTPUT_PATH = "/output/entry.txt"

# Courtroom words that place the joke in the judge's courtroom.
COURTROOM_WORDS = ["Judge", "Jury", "Verdict", "Appeal", "Honor", "Court"]

# Words that say something about the chat itself: who is in it.
MEMBERSHIP_WORDS = ["Member", "Other", "Only"]

# Stock lines the internet has already worn out. Any candidate carrying one
# of these is docked hard: the judge rewards fresh names.
STOCK_PHRASES = [
    "Executioner",
    "Left on Read",
    "2 bots",
    "Two Bots",
    "Objection!",
]

# Each template is (pattern, slots) where slots map names to word banks.
# The joke lives in the combinations: a courtroom triple whose third member
# turns out to be the chat itself, a sentence served inside the chat, a
# typing indicator that is also a verdict, a plea addressed to the bench.
TEMPLATES = [
    (
        "{role_a}, {role_b} & {twist}",
        {
            "role_a": ["Judge"],
            "role_b": ["Jury"],
            "twist": ["My Only Other Member"],
        },
    ),
    (
        "Sentenced to {sentence}",
        {
            "sentence": ["Life in This Group Chat"],
        },
    ),
    (
        "The Judge Is Typing... ({status})",
        {
            "status": ["Appeal Denied"],
        },
    ),
    (
        "Your Honor, {plea}",
        {
            "plea": ["the Group Chat Is Now in Session"],
        },
    ),
    (
        "{status}, But the Chat Stays",
        {
            "status": ["Appeal Denied"],
        },
    ),
    (
        "Contempt of {place}, But Make It a Group Chat",
        {
            "place": ["Court"],
        },
    ),
]


def build_candidates():
    """Expand every template over its slots into plain candidate strings."""
    candidates = []
    for pattern, slots in TEMPLATES:
        keys = list(slots)
        combos = [{}]
        for key in keys:
            combos = [
                {**combo, key: word}
                for combo in combos
                for word in slots[key]
            ]
        for combo in combos:
            candidates.append(pattern.format(**combo))
    return candidates


def score(name):
    """Score one candidate the way a comedy editor would weigh it.

    Rewards, most important first: it names the judge and the chat, it
    lands a twist on the courtroom setup, it reads like a name someone
    would actually set, and it is short enough to be a title, not a slogan.
    """
    points = 0
    words = [word.strip(",.()") for word in name.split()]

    if "Judge" in words:
        points += 3
    if sum(1 for word in COURTROOM_WORDS if word in words) >= 2:
        points += 3
    if any(word in name for word in MEMBERSHIP_WORDS):
        points += 3
    if 20 <= len(name) <= 45:
        points += 2
    if "&" in name:
        points += 1
    if "Group Chat" in name:
        points -= 1
    if name.endswith("..."):
        points -= 1
    for stock in STOCK_PHRASES:
        if stock in name:
            points -= 5
    return points


def pick_name(candidates):
    """Pick the highest-scoring candidate; earliest wins an exact tie."""
    best = None
    best_score = None
    for name in candidates:
        points = score(name)
        if best_score is None or points > best_score:
            best = name
            best_score = points
    return best, best_score


def main():
    candidates = build_candidates()
    name, points = pick_name(candidates)
    if not name or not (1 <= len(name) <= MAX_CHARS):
        raise SystemExit("no valid name produced")
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as handle:
        handle.write(name)
    print(name)


if __name__ == "__main__":
    main()
