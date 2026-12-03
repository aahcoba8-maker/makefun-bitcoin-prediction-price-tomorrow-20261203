#!/usr/bin/env python3
"""Bitcoin Prediction Price Tomorrow — make.fun entry.

Writes one short Bitcoin price forecast for the close of Sunday
6 December 2026 to ``MAKEFUN_OUTPUT_DIR/entry.txt`` (or ``/output``
when the variable is unset).

Derivation (Binance US public ticker, fetched live during the build,
3 Dec 2026 ~21:50 WIB; no network access at run time — the inputs
below are the fetched values, frozen as constants):

- 24h high before the flush:  $60,197.91
- 24h flush low:               $50,854.82
- Flush range:                 $9,343.09
- 24h change:                  -12.256% (a 12.3% capitulation day)
- Last price at fetch:         $52,318.39

Target = low + 23.6% of the flush range
       = 50,854.82 + 0.236 * 9,343.09
       = 53,059.79  ->  $53,060

Thesis: after a -12.3% capitulation day the bounce is shallow — it
stalls at the first Fibonacci retracement (23.6%) instead of retracing
half the flush. The call is void if price closes under the $50,855
flush low.

Stdlib only. Deterministic: same bytes on every run.
"""

import os

# --- Live inputs (Binance US, BTCUSDT 24h ticker, 3 Dec 2026 ~21:50 WIB) ---
HIGH = 60197.91        # 24h high before the flush
LOW = 50854.82         # 24h flush low
CHANGE_PCT = -12.256   # 24h price change, percent
RETRACE = 0.236        # 23.6% Fibonacci retracement of the flush range

# --- Derivation ---
FLUSH_RANGE = HIGH - LOW                       # 9,343.09
TARGET = round(LOW + RETRACE * FLUSH_RANGE)    # 53,060

ENTRY = (
    f"Bitcoin closes 6 December at ${TARGET:,}. "
    f"After the ${round(FLUSH_RANGE):,} flush from ${round(HIGH):,} "
    f"to ${round(LOW):,}, the bounce stalls at the 23.6% retracement "
    f"because a {abs(CHANGE_PCT):.1f}% capitulation day leaves sellers "
    f"in control; a close under ${round(LOW):,} voids the call."
)

# Banned hedging / vagueness markers (judge rewards a definite call).
BANNED = ("could", "might", "maybe", "around", "roughly",
          "approximately", "sekitar", "\u00b1")


def main() -> None:
    text = ENTRY

    # Gate (RULES.txt): UTF-8 text, 1 to 280 characters, not only
    # whitespace. Extra own gates: single line, one specific price,
    # no hedging, close dated 6 December.
    assert isinstance(text, str)
    assert 1 <= len(text) <= 280, f"entry is {len(text)} chars, must be 1-280"
    assert text.strip(), "entry must not be only whitespace"
    assert "\n" not in text, "entry must be a single line"
    assert "6 December" in text, "forecast must name the 6 December close"
    assert text.count("$") == 5, "entry must carry the concrete dollar levels"
    lowered = text.lower()
    for word in BANNED:
        assert word not in lowered, f"hedging marker found: {word!r}"
    text.encode("utf-8")  # must be valid UTF-8

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


if __name__ == "__main__":
    main()
