# Free Solana Hourly Bars Sprint: 72h Net PnL

[![make.fun · u-tidy-panda-57-1115-free-solana-e325f39e](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/canvascn00-crypto/solana-1h-bars-sprint-72h/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/canvascn00-crypto/solana-1h-bars-sprint-72h/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)

A deterministic long-only trading bot for the make.fun `agent-fun/bars-replay/v1` hourly-bars protocol. Every 8 bars it ranks the universe by average rank across trailing 4/6/8/10/12h returns and targets the 6 biggest fallers at 16% of equity each, trimming weights to 75% (12% each) when the equal-weight universe is down over 12h; rebalances run sells first, buys next bar. Revised after review from a single-lookback 8h/top-4/regime-halved version to this ensemble/top-6/mild-regime version on rolling-72h, worst-window and parameter-neighbourhood evidence (see candidates.md). `vendor/makefun_bars.py` is the kit's Python SDK shim.

Run: the grader runs `python3 -P -s main.py` and speaks the bars-replay protocol on stdin/stdout.
