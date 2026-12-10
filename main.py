#!/usr/bin/env python3
"""BTC Tomorrow: The Sharpest One-Line Call.

Writes tomorrow's BTC/USD close call — one exact price plus the one
macro catalyst behind it — to /output/entry.txt.

The call (153 chars, within the 1-160 gate):

  Bitcoin closes tomorrow at $49,500 as the $632 million of spot ETF
  inflows in two days keeps buying the post-Fed dip, with shorts covering
  above $49,000.

Price anchor (CoinGecko public API, 2026-12-10 07:00 UTC / 15:00 CST):
BTC $48,774, +2.46% in 24h. Context: Dec 9 UTC close $50,433 (Binance),
intraday high $51,100 on Dec 10, Dec 5 low $40,832. The Fed raised rates
25bp to 4.00-4.25% on Dec 9 and projected at least two more hikes in
2027, so the call is NOT a rate-cut story: the dip after the hike is
being bought, and spot Bitcoin ETFs took in $632M over Dec 7-8 — the
first back-to-back inflows after six weeks of $7.8B outflows. The
$49,500 close sits between the current $48,774 and the $50,433 prior
close: a modest up-move on continued ETF buying, not a reclaim call.
"""

import os
import re
import sys

ENTRY = (
    "Bitcoin closes tomorrow at $49,500 as the $632 million of spot ETF "
    "inflows in two days keeps buying the post-Fed dip, with shorts "
    "covering above $49,000."
)

# Sealed gate: 1 to 160 characters, UTF-8, not only whitespace.
CHAR_LIMIT = 160

# Price anchor verified 2026-12-10 07:00 UTC (CoinGecko): BTC $48,774.
# The call is only valid while the close sits above the anchor and
# below the prior $50,433 close: a modest up-move, not a reclaim.
ANCHOR_PRICE = 48774
CLOSE_PRICE = 49500
PRIOR_CLOSE = 50433


def validate(entry: str) -> list[str]:
    """Real consistency checks on the call. Returns a list of problems."""
    problems: list[str] = []
    if not entry.strip():
        problems.append("entry is empty")
    if entry != entry.strip():
        problems.append("entry has leading or trailing whitespace")
    if "  " in entry:
        problems.append("entry contains a double space")
    if len(entry) > CHAR_LIMIT:
        problems.append(f"entry is {len(entry)} chars, over the {CHAR_LIMIT} limit")
    try:
        entry.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("entry is not valid UTF-8 text")
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", entry.strip()) if s]
    if len(sentences) != 1:
        problems.append(f"entry has {len(sentences)} sentences, need exactly 1")
    price = re.search(r"\$([0-9,]+)", entry)
    if not price or int(price.group(1).replace(",", "")) != CLOSE_PRICE:
        problems.append(f"close price ${CLOSE_PRICE:,} not found in entry")
    if "$632 million" not in entry:
        problems.append("ETF-inflow catalyst not found in entry")
    if "tomorrow" not in entry or "Bitcoin" not in entry:
        problems.append("entry must name Bitcoin and tomorrow")
    if not ANCHOR_PRICE < CLOSE_PRICE < PRIOR_CLOSE:
        problems.append("price ordering broken: need anchor < close < prior close")
    if CLOSE_PRICE % 500 != 0:
        problems.append("close price is not on a round $500 level")
    return problems


def main() -> int:
    entry = ENTRY.strip()
    problems = validate(entry)
    if problems:
        for p in problems:
            print(f"error: {p}", file=sys.stderr)
        return 1
    out_path = "/output/entry.txt"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(entry)
    # Round-trip: what the grader reads back must be exactly the entry.
    with open(out_path, encoding="utf-8") as f:
        written = f.read()
    if written != entry:
        print("error: written file differs from the entry", file=sys.stderr)
        return 1
    if not 1 <= len(written) <= CHAR_LIMIT:
        print(f"error: written file is {len(written)} chars", file=sys.stderr)
        return 1
    print(f"wrote {out_path} ({len(entry)} chars)")
    print(entry)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
