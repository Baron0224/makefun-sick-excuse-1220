#!/usr/bin/env python3
"""Sick-day excuse entry v2: the watch filed a crash report.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 160 characters,
      not only white space.
    * The entry is one line: an excuse for calling in sick
      to work.

How the judge ranks excuses, most important first:
    1. It is a one-line excuse for calling in sick to work;
       anything else loses to any excuse that is.
    2. Funniest: the excuse that makes a reader laugh most.
    3. Lands hardest: the strongest immediate comic impact,
       with a punchline that hits cleanly.
    4. Single-line form: it reads as one line rather than a
       multi-line scene.
    5. Fits the stated limit of at most 160 characters.

Why v1 is being replaced:
    * v1 ("The thermometer won't testify") placed 1647 of
      4094 in round 2. The entries ranked directly around
      it run on body-as-institution mechanisms ("Outvoted
      by My Own Immune System", "Logged as an Earthquake,
      Dead Till Noon", "Morse Cough"): the body is treated
      as a committee, a courtroom or a disaster report. The
      thermometer-witness line sits inside that same
      family and reads as a mild recognition gag rather
      than a hard landing (criteria 2 and 3). v2 changes
      the mechanism to a piece of consumer technology
      misreading the body, which none of the neighbouring
      entries use.

Candidate adjudication against the five criteria:
    * Union draft: "I can't come in: my immune system has
      unionized and voted to strike until further notice."
      Clean, but it is the outvoted-immune-system mechanism
      already ranked beside v1, so it buys no freshness.
    * Kazoo draft: "Can't come in, I sound like a kazoo
      full of gravel; meetings would need subtitles." The
      subtitles turn is good, but the excuse needs two
      beats to land (voice first, subtitles second), which
      softens criterion 3.
    * Watch draft, the winner: one sneeze, one device, one
      misreading. A smartwatch's crash detection asking
      whether the wearer has been in a car crash is a
      specific, current, instantly pictured detail, and
      the whole excuse is the single punch (criteria 2
      and 3). "Calling in sick:" opens in excuse form, so
      criterion 1 is met in the first three words.

Why the winner's exact wording is locked:
    * "Calling in sick:" is the excuse form itself; the
      line cannot be mistaken for anything else.
    * "I sneezed so hard" sets the cause in four words and
      leaves the rest of the line for the consequence.
    * "my watch asked if I had been in a car crash" is the
      whole joke in one clause: the body produced an event
      violent enough to trigger emergency software, which
      is a stronger sick note than any thermometer.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 160

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
EXCUSE_OPENING = "Calling in sick:"
CAUSE_DETAIL = "I sneezed so hard"
PUNCHLINE = "my watch asked if I had been in a car crash"

ENTRY = (
    "Calling in sick: I sneezed so hard "
    "my watch asked if I had been in a car crash."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and a single clean line.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: excuse form, addressed to work.
    assert text.startswith(EXCUSE_OPENING)
    # Criteria 2 and 3: cause first, single punchline last.
    assert CAUSE_DETAIL in text
    assert PUNCHLINE in text
    assert text.index(CAUSE_DETAIL) < text.index(PUNCHLINE)
    assert text.endswith("car crash.")
    # Criterion 4: one line, one scene, no links.
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the punch must stay a single clause, so lock
    # the word count well inside the character gate.
    assert len(text.split()) <= 20, len(text.split())
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
