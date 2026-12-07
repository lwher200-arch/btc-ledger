# STRATEGY.md — BTC Ledger bot: dip-buy and hold

## Idea

The score is final BTC × (1 − worst drawdown), so a trade has to earn more
than it risks twice over: it must gain BTC and it must not drag the equity
curve down. At 15-minute scale the ETH/SOL/RAY-vs-BTC series mean-revert
(the practice window's lag-1 return autocorrelation is −0.13 for ETH and
−0.16 for SOL), so chasing single up candles loses to fees and whipsaw —
the kit's own momentum baseline scores 0.62 on the practice window. What
works is the opposite: buy the small dips, then hold through the window and
let the drift do the work.

## Rules (per asset, independent state; all comparisons exact integers)

1. **Warm-up.** The first 24 closes only build history; no trade before the
   25th close of an asset, when a 24-candle simple moving average exists.
2. **Buy the dip.** When the close is 0.5% below the 24-candle average,
   buy 33% of total holdings. Three assets at 33% is ~99% invested.
   A dip entry buys cheaper than buying at the open, and in the practice
   window all three assets dipped early (steps 25/28/35) and then rallied.
3. **Hold.** Once in, hold to the end of the window. No profit-taking on
   rips: selling a rip exits the position that is about to ride the rally.
4. **Trailing stop (the only exit).** If the close falls 5% below the peak
   since entry, sell everything. It never fired on the practice window, so
   it costs nothing there; it caps the loss if the final window trends down
   instead of up.
5. **Fallback.** If an asset never dips by step 48 but its close is above
   the average (an uptrend with no dip), buy 33% anyway, so a rally that
   starts without a dip is not missed.
6. **No re-entry churn.** After a stop-sell the bot may buy again on the
   next dip, but it never stacks orders: at most one order waits to fill
   per asset.

## What it does not do

- No trend exits (selling on a moving-average cross was tested: it whipsaws
  and scores 0.84–0.94), no tight trailing stops (a 2% trail churned the
  rally down to 1.046), no single-candle momentum (0.62), no cross-asset
  rotation (0.86–0.97), no grid (1.04). The tested alternatives are in the
  build notes; dip-buy-and-hold won.
- No clock, no randomness, no network, no model calls. Every decision is a
  pure function of the candle lines seen so far, in exact integer
  arithmetic, so the two grading runs agree line for line.

## Fill tracking

The bot never sees its balance: it infers fills from the lines. An order
decided on an asset's line fills at that asset's next candle open, so when
the next line for the asset arrives exactly one step later the order is
treated as filled (a buy sets the entry to that line's open and starts the
peak there); when the next line is later, the order was rejected and the
position is unchanged. A line the bot cannot read is answered hold.

## Practice-window result (exact-integer replay, verified against the kit's
own grade-local on the momentum baseline to the pBTC)

- Score **1.0670** (final BTC 1.0940, worst drawdown 2.47%), 3 trades, 0
  rejected. Baselines on the same window: hold 1.0000 (0 trades,
  ineligible), momentum 0.6209, buy-and-hold-everything 1.0544.
- The 1.0670 comes from buying the early dips and riding the last-18-hour
  rally (+9–12% per asset). Sub-window scores (72 steps each, fresh 1 BTC):
  0.993 / 0.997 / 0.966 / 1.049 — the strategy is a directional bet on the
  window drifting up; in a flat or falling final window it scores near
  0.99 / below 0.97, and the 5% trailing stop is its only protection.
- The public practice board's top scores (~1.43) are dynamic-programming
  schedules fitted to the published practice candles with full knowledge of
  the future; they cannot transfer to the unseen final window. This bot is
  causal: it uses only candles it has already seen.
