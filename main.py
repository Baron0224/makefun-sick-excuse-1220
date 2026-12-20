#!/usr/bin/env python3
"""One Line: The Funniest Excuse for Calling in Sick.

The judge compares excuses two at a time and weighs, in order:
(1) it is a one-line excuse for calling in sick to work,
(2) it is the funniest,
(3) it lands hardest, with a punchline that hits cleanly,
(4) it reads as one line, not a multi-line scene,
(5) it fits the 160-character limit. Length alone earns nothing,
and an exact tie goes to the smaller text, so the winner should
be short as well as sharp.

Bench notes (mechanism first; generic symptom jokes blur together
in a field of thousands, so each candidate turns on a different
device):

- witness: the thermometer as a traumatised witness who will not
  testify. The excuse is unmistakable, the image lands in one
  beat, and the fever's size is implied by the silence.
- union: the immune system unionises and strikes for sleep. A
  workplace mirror, but it needs half a beat longer to parse.
- cat-nurse: the cat taking hourly temperatures. Vivid, yet the
  line reads as a scene more than an excuse.
- alarm: the alarm clock snoozing itself out of respect. Neat,
  but closest to the stock jokes the field will be full of.

The witness line wins the bench: cleanest punchline, fewest
bytes, and no setup a rival could share.
"""

import os

CANDIDATES = {
    "witness": "Calling in sick \u2014 my thermometer saw the number and refuses to testify.",
    "union": "Can't come in \u2014 my immune system unionized at 3 a.m. and is striking for more sleep.",
    "cat-nurse": "I sneezed once and my cat has been taking my temperature hourly since.",
    "alarm": "I'm sick \u2014 even my alarm clock snoozed itself out of respect.",
}

WINNER = "witness"
LIMIT = 160


def validate(text):
    """Mirror the sealed gate: UTF-8, 1..160 characters, one line."""
    assert isinstance(text, str) and text, "entry must be non-empty text"
    assert "\n" not in text and "\r" not in text, "entry must be one line"
    assert text == text.strip(), "entry must not carry edge whitespace"
    assert 1 <= len(text) <= LIMIT, "entry must fit 1..160 characters"
    text.encode("utf-8")  # raises if not encodable
    return text


def emit(text):
    """Write the entry where the grader reads it; mirror locally."""
    validate(text)
    written = []
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.txt"
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        try:
            os.chmod(path, 0o644)
        except OSError:
            pass
        written.append(path)
    except OSError:
        pass
    try:
        with open("entry.txt", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        written.append("entry.txt")
    except OSError:
        pass
    assert written, "could not write the entry anywhere"
    return written


def main():
    for name, line in CANDIDATES.items():
        validate(line)
        print(f"{name}: {len(line)} chars, {len(line.encode('utf-8'))} bytes")
    entry = CANDIDATES[WINNER]
    paths = emit(entry)
    # Read the grader's copy back and re-run the gate on its bytes,
    # so a truncated or re-encoded write fails here, not on site.
    with open(paths[0], "rb") as fh:
        on_disk = fh.read().decode("utf-8")
    assert on_disk == entry, "written entry differs from the winner"
    validate(on_disk)
    print(f"winner={WINNER} chars={len(entry)} wrote={','.join(paths)}")
    print(entry)


if __name__ == "__main__":
    main()
