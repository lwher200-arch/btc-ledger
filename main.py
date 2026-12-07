# BTC Ledger bot: dip-buy and hold, with a trailing stop.
#
# Strategy (see STRATEGY.md): per asset, buy 33% of total holdings when its
# close dips 0.5% below its 24-candle simple moving average, then hold to the
# end of the window; sell everything if the close falls 5% below the peak
# since entry. If an asset never dips by step 48, buy 33% on the trend
# (close above the average) so a rally that starts without a dip is not
# missed. Fully deterministic, exact integer arithmetic, no clock, no
# randomness, no network: every decision is a pure function of the candle
# lines seen so far.
#
# Protocol (agent-fun/btc-ledger/v1): one JSON candle line on stdin, exactly
# one JSON decision line on stdout before the next line is sent; stdin closes
# after the last line, then exit. A line it cannot read is answered hold, so
# the bot stays in lockstep whatever comes.

import json
import sys

STEP_MS = 15 * 60_000
HOLD = '{"action":"hold"}\n'

# Per-asset state: closes [(t, close)], held flag, pending order
# (side, t of the line it was decided on), entry open, peak close.
closes = {}
held = {}
pending = {}
entry = {}
peak = {}


def sma24(asset):
    """Sum of the last 24 closes, or None when fewer are known."""
    h = closes.get(asset)
    if h is None or len(h) < 24:
        return None
    return sum(c for _, c in h[-24:])


def observe(cd):
    """Record this line's close; confirm a pending fill of this asset."""
    asset = cd["asset"]
    t = cd["t"]
    h = closes.setdefault(asset, [])
    if not h or h[-1][0] != t:
        h.append((t, cd["close"]))
    pn = pending.get(asset)
    if pn is not None:
        if t == pn[1] + STEP_MS:
            # The order filled at this candle's open.
            held[asset] = pn[0] == "buy"
            if pn[0] == "buy":
                entry[asset] = cd["open"]
                peak[asset] = cd["open"]
            pending[asset] = None
        elif t > pn[1] + STEP_MS:
            # No candle at the next step: the order was rejected.
            pending[asset] = None


def order(asset, side, pct, t):
    """Record a buy/sell decision (pending until the next line confirms
    the fill) and return its answer line. A second order while one waits
    is never sent: answer hold instead."""
    if pending.get(asset) is not None:
        return HOLD
    pending[asset] = (side, t)
    return '{"action":"%s","pct":%d}\n' % (side, pct)


def decide(line):
    """The decision for one candle line. Any line it cannot read is
    answered hold."""
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset = c.get("asset")
    t = c.get("t")
    o = c.get("open")
    k = c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(o, str) and o.isascii() and o.isdigit()
            and isinstance(k, str) and k.isascii() and k.isdigit()):
        return HOLD
    if len(o) > 20 or len(k) > 20:
        return HOLD
    cd = {"asset": asset, "t": t, "open": int(o), "close": int(k)}
    observe(cd)
    h = closes[asset]
    if len(h) < 25:
        return HOLD
    s24 = sma24(asset)
    close = cd["close"]
    t0 = h[0][0]
    step = (t - t0) // STEP_MS
    if held.get(asset, False):
        if asset in entry and close > peak[asset]:
            peak[asset] = close
        # Trailing stop: 5% below the peak since entry (exact integers:
        # close < peak * 0.95  <=>  close * 20 < peak * 19).
        if asset in entry and close * 20 < peak[asset] * 19:
            return order(asset, "sell", 100, t)
        return HOLD
    # Dip: close 0.5% below the 24-candle average (exact integers:
    # close < sum24 / 24 * 0.995  <=>  close * 4800 < sum24 * 199).
    if close * 4800 < s24 * 199:
        return order(asset, "buy", 33, t)
    # Fallback: no dip by step 48, but the trend is up: buy anyway.
    if step >= 48 and close * 24 > s24:
        return order(asset, "buy", 33, t)
    return HOLD


def main():
    """Answer every line on stdin with one decision line on stdout,
    flushed at once, until end of input."""
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(decide(line))
        out.flush()


if __name__ == "__main__":
    main()
