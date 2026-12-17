#!/usr/bin/env python3
"""Two Hours Late, One Perfect Excuse.

Writes one short text message to /output/entry.txt: the excuse a person
fires off to their boss after waking up two hours late.

Draft candidates considered (all on-scenario, addressed to the boss):
  1. Sunday confusion + mismatched shoes.
  2. Apparently-it-is-Tuesday + inside-out shirt.
  3. Dream meeting ran over + toothpaste on chin.
  4. Dream meeting ran over + two different shoes + please don't fire me.
"""

import os

CANDIDATES = [
    "Sorry boss, woke up two hours late convinced it was Sunday. "
    "I'm sprinting in now wearing two different shoes.",
    "Boss, so sorry, just woke up, it's apparently Tuesday?? "
    "Running in now, still wearing yesterday's shirt inside-out.",
    "Sorry boss, just woke up two hours late, my dream had a meeting "
    "that ran over. Sprinting in now, toothpaste still on my chin.",
    "Boss, sorry, just woke up two hours late: my dream meeting ran "
    "over. Sprinting in now in two different shoes, please don't fire me.",
]


# Editorial scores per candidate, judged in the brief's order:
# (funniest ridiculous detail, relatable oversleep panic,
#  originality vs. stock alarm lines, believable flustered send).
# The dream-meeting excuse wins on originality (no alarm cliché), the
# mismatched shoes give a visual panic detail, and "please don't fire
# me" is the desperate sign-off a genuinely flustered person sends.
SCORES = [
    (3, 5, 3, 5),  # Sunday + shoes: relatable, but a familiar mix-up
    (4, 4, 3, 4),  # Tuesday?? + inside-out shirt
    (4, 4, 5, 4),  # dream meeting + toothpaste chin
    (5, 5, 5, 5),  # dream meeting + two shoes + don't fire me
]

MAX_WORDS = 25
MAX_CHARS = 180


def valid(text):
    """Gate: 1-180 UTF-8 chars, not only whitespace, at most 25 words."""
    return (
        1 <= len(text) <= MAX_CHARS
        and text.strip() != ""
        and len(text.split()) <= MAX_WORDS
    )


def choose():
    """Pick the highest-scoring candidate that passes the gate.

    Ties break toward the shorter text, matching the smaller-is-better
    tie-break, without letting length override funniness.
    """
    ranked = sorted(
        zip(SCORES, CANDIDATES),
        key=lambda pair: (pair[0], -len(pair[1])),
        reverse=True,
    )
    for _score, text in ranked:
        if valid(text):
            return text
    raise ValueError("no candidate passes the gate")


def output_path():
    """Entry path: $MAKEFUN_OUTPUT_DIR/entry.txt, else /output/entry.txt."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(directory, "entry.txt")


def write_entry(text, path=None):
    """Write the entry atomically, creating the output directory if needed.

    The text goes to a sibling temp file first, is chmodded 0644 there
    (so the grader running as another user can read it; /output itself
    is never chmodded, as it is a root-owned mount point in the
    grader), then renamed into place and read back to verify the
    bytes on disk are exactly the chosen excuse.
    """
    if path is None:
        path = output_path()
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text + "\n")
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, path)
    with open(path, "r", encoding="utf-8") as f:
        if f.read() != text + "\n":
            raise ValueError("entry.txt read-back does not match chosen text")


def main():
    text = choose()
    if not valid(text):  # defensive: choose() already enforces the gate
        raise ValueError("chosen text fails the gate")
    write_entry(text)


if __name__ == "__main__":
    main()
