"""Solana 1h bars sprint: ensemble mean-reversion with a mild regime filter.

Strategy (long only, deterministic, no fitted per-asset parameters):
- Every 8 bars, after 8 bars of the scored window, rank the universe by
  average rank across trailing 4/6/8/10/12h returns (lookbacks longer than
  the available history are skipped until enough bars exist) and target
  the 6 biggest fallers whose average trailing return is negative, at
  16% of equity each (96% invested when six fallers exist).
- Regime filter: if the equal-weight universe is down over the trailing
  12h, trim every target to 75% (16% -> 12% per name) instead of halving
  or going to cash, so a rebound is still captured at reduced risk.
- Rebalance in two steps because sell proceeds cannot fund buys in the
  same reply: sells/reductions first, buys on the next bar.
- Dust filter: skip adjustments under 0.5% of equity to save fees.
- Slippage cap 300 bps: wide enough to fill hourly moves, tight enough to
  refuse a broken print.

Revision after review (see candidates.md): the original single-lookback
8h/top-4/regime-halved version was dev-fitted (fragile parameter
neighbourhood and rebalance phase). This ensemble/top-6/75%-regime
version was chosen on rolling-72h windows, worst-window tail, and
one-at-a-time parameter-neighbourhood averages, not on the single best
dev number. Dev-window replay (136 bars, fills at next open, 10bps fee
+ 5bps slippage): about +$533 net PnL on $10,000 vs about -$858 for
buy-and-hold; max drawdown about 3.2%; rolling 72h windows beat
buy-and-hold in 5 of 5. Pure buy-and-hold is not a shippable fallback:
placement requires finishing strictly above the buy-and-hold baseline,
and an equal copy only ties it (minus any fee difference).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

LOOKBACKS = (4, 6, 8, 10, 12)  # hours of return averaged by rank
FIRST_REBALANCE = 8   # scored bars before the first rebalance
REBALANCE_EVERY = 8   # hours between rebalances
TOP_N = 6             # names held
WEIGHT_BPS = 1600     # 16% of equity per name (cap is 2500 bps)
REGIME_LOOKBACK = 12  # hours for the market-regime filter
REGIME_WEIGHT_BPS = 1200  # 75% of WEIGHT_BPS when the universe is down
MAX_SLIPPAGE_BPS = 300

history = {}      # symbol -> list of closes (ints at price_scale), by batch
pending_buys = None  # target weights (bps) whose buys go out next bar


def target_weights(state):
    """Target weight in bps per symbol, from closes up to the current bar."""
    seq = state.seq
    # Market regime: equal-weight trailing return over REGIME_LOOKBACK bars
    # (or since the window opened, if shorter).
    back = min(REGIME_LOOKBACK, seq)
    market_down = False
    if back > 0:
        total = 0.0
        counted = 0
        for symbol, closes in history.items():
            if closes[seq] and closes[seq - back]:
                total += closes[seq] / closes[seq - back] - 1.0
                counted += 1
        market_down = counted > 0 and total < 0
    weight = REGIME_WEIGHT_BPS if market_down else WEIGHT_BPS

    # Ensemble ranking: average rank (0 = biggest faller) across every
    # lookback the available history supports, so no single horizon
    # decides the book.
    rank_sum = {}
    return_sum = {}
    return_count = {}
    for lookback in LOOKBACKS:
        if seq < lookback:
            continue
        returns = {}
        for symbol, closes in history.items():
            now, then = closes[seq], closes[seq - lookback]
            if now and then:
                returns[symbol] = now / then - 1.0
        for rank, symbol in enumerate(sorted(returns, key=lambda s: (returns[s], s))):
            rank_sum[symbol] = rank_sum.get(symbol, 0) + rank
            return_sum[symbol] = return_sum.get(symbol, 0.0) + returns[symbol]
            return_count[symbol] = return_count.get(symbol, 0) + 1
    fallers = [symbol for symbol in rank_sum
               if return_sum[symbol] / return_count[symbol] < 0]
    fallers.sort(key=lambda s: (rank_sum[s], s))
    return {symbol: weight for symbol in fallers[:TOP_N]}


def orders_for(state, targets, side):
    """Buy or sell orders moving positions toward targets (bps of equity)."""
    orders = []
    cash_left = state.cash
    dust = state.equity // 200  # 0.5% of equity
    symbols = sorted(set(targets) | set(state.positions))
    for symbol in symbols:
        held = state.positions.get(symbol)
        held_value = state.value(symbol, held.qty) if held else 0
        target_value = targets.get(symbol, 0) * state.equity // 10_000
        diff = target_value - held_value
        if side == "sell" and diff < -dust and held:
            # Sell the excess fraction of the position (all of it on exit).
            qty = held.qty if target_value == 0 else held.qty * (-diff) // held_value
            if qty > 0:
                orders.append({"side": "sell", "symbol": symbol, "qty": qty,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
        elif side == "buy" and diff > dust:
            spend = min(diff, cash_left)
            room = state.weight_room(symbol)
            spend = min(spend, room) if room > 0 else 0
            if spend >= int(state.hello["fees"]["min_notional_quote_units"]):
                cash_left -= spend
                orders.append({"side": "buy", "symbol": symbol,
                               "notional_quote_units": spend,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
    return orders[: state.hello["caps"]["max_orders_per_bar"]]


def on_batch(state, batch):
    global pending_buys
    for symbol in state.symbols:
        history.setdefault(symbol, []).append(state.close(symbol))

    if state.warming_up:
        return []
    # Second step of a rebalance: buys, now that sell proceeds are in cash.
    if pending_buys is not None:
        targets, pending_buys = pending_buys, None
        return orders_for(state, targets, "buy")
    # First step on rebalance bars: sells/reductions toward the new target.
    rel = state.seq - state.warmup_bars
    if rel >= FIRST_REBALANCE and (rel - FIRST_REBALANCE) % REBALANCE_EVERY == 0:
        targets = target_weights(state)
        pending_buys = targets
        return orders_for(state, targets, "sell")
    return []


makefun_bars.run(on_batch)
