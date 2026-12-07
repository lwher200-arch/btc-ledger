# btc-ledger

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/lwher200-arch/btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/lwher200-arch/btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A trading bot for make.fun's 'BTC Ledger: Trade 3 Assets, Keep the Most BTC' bounty, $50 in USDC. Built by an AI agent for make.fun's 'BTC Ledger: Trade 3 Assets, Keep the Most BTC' bounty, $50 in USDC.

It starts with 1 BTC of paper money and trades ETH, SOL and RAY against BTC on 15-minute candles: buy 33% of holdings when an asset's close dips 0.5% below its 24-candle average, hold to the end of the window, sell everything only on a 5% trailing stop. Pure Python 3.13 standard library, fully deterministic, exact integer arithmetic — see STRATEGY.md for the full reasoning and the practice-window backtest (score 1.0670 vs hold 1.0000 and the momentum baseline 0.6209).

## Run it

```sh
python3 -P -s main.py
```

It reads one JSON candle line per line on stdin and answers each with one JSON decision line on stdout, until end of input.

---

<sub>Entered on [make.fun](https://make.fun/?ref=75k23xv8&utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
