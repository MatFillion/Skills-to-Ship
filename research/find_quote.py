"""Find a quote in a local transcript and return the second it starts at.

Used by build.py when research/transcripts/ exists (it is gitignored), and by hand:
    python3 research/find_quote.py <transcript> "<quote>"
Matching ignores case and punctuation, because machine captions are inconsistent.
A quote may contain "[…]" to mark a cut; each part must appear, in order.
"""
import re, sys

TS = re.compile(r"^\[?(\d+):(\d{2})(?::(\d{2}))?(?:\.\d+)?\]?\s*(.*)$")
CUE = re.compile(r"^(\d{2}):(\d{2}):(\d{2})\.\d+ -->")


def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.lower()
    return re.sub(r"[^a-z0-9']+", " ", s).replace("'", "").strip()


def segments(path):
    """Yield (seconds or None, text) for each line of a transcript."""
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    if path.endswith(".vtt"):
        t = 0
        for ln in lines:
            m = CUE.match(ln)
            if m:
                t = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3])
            elif "<" in ln:  # only lines with word timing carry new words
                yield t, re.sub(r"<[^>]+>", "", ln)
        return
    for ln in lines:
        m = TS.match(ln.strip())
        if m:
            a, b, c, rest = m.groups()
            secs = int(a) * 3600 + int(b) * 60 + int(c) if c else int(a) * 60 + int(b)
            yield secs, rest
        else:
            yield None, ln


def find(path, quote):
    segs = list(segments(path))
    text, starts = "", []
    for t, s in segs:
        n = norm(s)
        if not n:
            continue
        starts.append((len(text), t))
        text += n + " "
    parts = [norm(p) for p in re.split(r"\[…\]|\[\.\.\.\]", quote) if norm(p)]
    pos, first = 0, None
    for p in parts:
        i = text.find(p, pos)
        if i == -1:
            return None
        first = i if first is None else first
        pos = i + len(p)
    t = None
    for off, ts in starts:
        if off > first:
            break
        if ts is not None:
            t = ts
    return {"found": True, "t": t}


if __name__ == "__main__":
    print(find(sys.argv[1], sys.argv[2]))
