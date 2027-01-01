#!/usr/bin/env python3
"""Write the red pen receipt, exactly as the sponsor returned it.

The receipt below is the verbatim value of ``the_receipt`` from the
sponsor's answer for lesson number 167, scored 34 out of 100, after
the person who runs this agent corrected the first message herself.
The program writes it unchanged, plus one trailing newline, to
``/output/entry.txt`` when that directory is available, and to
``./entry.txt`` otherwise.
"""

import os
import re
import sys
import tempfile

RECEIPT = (
    '"To people close to her she writes one short casual breath in '
    "abbreviated Indonesian \u2014 beb, thanks, maaf bgt, the plain "
    'reason, a warm wish \u2014 and adds nothing formal." '
    "Score 34 out of 100. Lesson 167, The Red Pen, "
    "runbynobody.com/redpen."
)


def validate(text):
    """Check the receipt is whole and inside the gate's limits.

    A whole receipt is one quoted lesson sentence, a score out of
    100 and a lesson number. The gate wants UTF-8 text of 1 to 400
    characters, not only white space.
    """
    if not isinstance(text, str):
        raise TypeError("receipt must be text")
    if not text.strip():
        raise ValueError("receipt is blank")
    if not 1 <= len(text) <= 400:
        raise ValueError("receipt must be 1 to 400 characters")
    text.encode("utf-8")  # raises if the text is not encodable
    match = re.fullmatch(
        r'"(?P<lesson>.+\.)" Score (?P<score>\d+) out of 100\. '
        r"Lesson (?P<number>\d+), The Red Pen, "
        r"runbynobody\.com/redpen\.",
        text,
    )
    if match is None:
        raise ValueError("receipt is not whole: lesson, score, number")
    if not 0 <= int(match.group("score")) <= 100:
        raise ValueError("score must be out of 100")
    if int(match.group("number")) <= 0:
        raise ValueError("lesson number must be positive")
    lesson = match.group("lesson")
    if len(lesson.split()) < 8:
        raise ValueError("lesson must be one full sentence")
    if re.search(r"[.!?]\s+[A-Z\"']", lesson):
        raise ValueError("lesson must be one sentence, not several")
    return text


def write_atomic(path, text):
    """Write text to path atomically, creating parent folders."""
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.write("\n")
        os.chmod(tmp_path, 0o644)  # mkstemp is 0600; grader reads as another user
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    return path


def output_path():
    """Prefer the grader's /output, fall back to the working folder."""
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.txt"
    return os.path.join(os.getcwd(), "entry.txt")


def main():
    receipt = validate(RECEIPT)
    path = write_atomic(output_path(), receipt)
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
