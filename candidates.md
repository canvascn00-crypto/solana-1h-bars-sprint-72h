# Candidates — Solana 1h bars sprint

Win rate: top 10 paid / ~2252 entries ≈ 0.44%. Objective task (72h forward
net PnL, must beat buy-and-hold), so this got the deep treatment: local
replay of the kit dev window (136 hourly bars, 7 symbols, $10,000 capital,
25% max weight, 10bps fee + 5bps slippage, fills at next open).

Past winners: blind/sealed — no past winner entries are visible, so the
approach follows the house baselines in the kit (buy-and-hold, momentum,
EMA-cross, etc.) and dev-window replay instead. Dev window regime: every
symbol fell (SOL -8.9%, RAY -14.7%, WETH -2.9%); buy-and-hold ≈ -$859.

## Candidate A (chosen): 8h mean-reversion + regime filter
Every 8 bars target the 4 biggest 8h fallers at 24% each; halve weights
when the equal-weight universe is down over 12h; sells first, buys next bar.
- Full dev 136 bars: ≈ +$383, ~63 trades, max DD ≈ 2.6% (BH ≈ -$859).
- Rolling 72h windows (starts 0/16/32/48/64): +486/+342/+101/-137/-98,
  beating BH (-676/-589/-5/-498/-300) in all five; 30-34 trades each
  (guardrail: ≥8 trades, DD ≤25% — both comfortably met).
- Without the regime filter: +$618 full but DD 5.9% and worse tail rolls
  (-349/-240); the filter trades upside for a much smaller drawdown.
- Sensitivity: neighbours are much worse (dip L12/R8 ≈ -$943, L6/R6 ≈ -$571,
  L8/R12 ≈ -$687 full-window), so L8/R8 is partly dev-fitted; the regime
  filter and 4-name diversification are the robustness hedge, and exposure
  stays long so an up-market final still participates.

## Candidate B: 12h cross-sectional momentum + market filter
Top 4 by 12h return, only when market 12h return positive.
- Full dev ≈ +$252; rolling 72h +259/-43/-72/0/0 — sits in cash in a
  downtrend (safe vs BH) but gives up the mean-reversion bounce and can
  miss a rising final if the first 12h are red.

## Candidate C: EMA 12/48 trend, top 4
- Full dev ≈ -$71, rolling 72h mostly small negatives; too slow for a
  72-bar final with no warm-up history.

Chosen A: best dev PnL with drawdown control, beats BH in every rolling
72h dev window, trades often enough for the guardrail, and stays invested
(halved, not flat) in downtrends.

## Revision 1 (DeepSeek review REVISE — disposition)

Reviewer verdict: REVISE, simulated 5.5/10, expected rank ~1700–2250/2252.
Layer 1 (platform floor) passed. Layer 2 faults: the L8/R8 dip rule is
dev-fitted (neighbours far worse), and the 12h regime halving cuts upside
in a rebound. Suggested fixes: walk-forward-verify the rule, or drop the
regime halving (24% flat) and re-run rolling-72h; ship pure buy-and-hold
if that does not beat buy-and-hold on ≥4/5 rolls.

Pure buy-and-hold is **not** a shippable fallback, recorded explicitly:
placement requires finishing strictly above the house buy-and-hold
baseline, and an equal-weight copy only ties it (before any fee
difference), so it cannot take a paid place. It was therefore not
considered as a final version; the choice had to be among rules that can
beat the baseline.

Method: same self-written protocol harness as the original build (dev
136 bars, decisions on close, sells fill next open, buys decided next
bar and fill the open after, 10bps fee + 5bps slippage, $10,000, final
flatten at last close less cost). Calibration check: it reproduces the
original numbers (buy-and-hold full −$858, rolls
−675/−588/−5/−497/−299; original version +$383, rolls
+486/+341/+101/−137/−97). Rolling windows start at bars 0/16/32/48/64,
72 bars each, standalone (no warm-up history). Note the rolls overlap
and the dev window is a single down-regime sample, so this is
walk-forward-style evidence, not independent out-of-sample proof; there
is no up-market dev evidence for any candidate.

### Measured comparison (net PnL $, $10,000 capital)

| Version | Full 136 | Max DD | Rolling 72h (0/16/32/48/64) | Beat BH | Worst roll | Mean excess vs BH |
|---|---:|---:|---|---:|---:|---:|
| Buy-and-hold | −858 | 10.9% | −675/−588/−5/−497/−299 | — | −675 | — |
| A. Original L8/R8 top4, regime halved (24%→12%) | +383 | 2.6% | +486/+341/+101/−137/−97 | 5/5 | −137 | +552 |
| B. No regime, 24% flat (reviewer's test) | +684 | 5.2% | +901/+609/+126/−276/−199 | 5/5 | −276 | +645 |
| C. Ensemble L6/8/12 rank, top5, regime 75% | +463 | 3.7% | +628/+397/+41/−212/−126 | 5/5 | −212 | +558 |
| D. **Chosen: ensemble L4/6/8/10/12 rank, top6 at 16%, regime 75% (→12%)** | **+533** | **3.2%** | **+641/+439/+57/−170/−102** | **5/5** | **−170** | **+586** |
| BH base 8%×7 + 10% dip tilt (reviewer's overlay idea) | −63 | 6.4% | +172/+510/+68/−340/−261 | 5/5 | −340 | +443 |
| Ensemble top4 vol-weighted, regime halved | +312 | 2.8% | +469/+317/+73/−160/−152 | 5/5 | −160 | +522 |
| Staggered/blended rebalance R4 (phase hedge) | −152 | 4.9% | +30/+170/−64/−301/−194 | 4/5 | −301 | +341 |

B passes the reviewer's ≥4/5 test (5/5), so even by that rule pure
buy-and-hold was not triggered. (B's re-run supersedes the earlier
"+$618, tail −349/−240" note above, which came from a pre-calibration
variant; under the calibrated harness B is +$684 with tail −276/−199.)
Rolling trade counts: A 33/34/32/30/29, B 32/33/32/31/29,
D 44/44/37/36/29 — all far above the ≥8-trade guardrail, DD far below
the 25% cap.

### Parameter neighbourhood (average, not single point)

One-at-a-time perturbations around each version (22 configs each:
rebalance period 6/7/9/10, top-N 3–6, lookback sets
6/7/8/9/10/{6,8,12}/{4,6,8,10,12}/{8,12}, regime factor
none/0.5/0.65/0.75/0.85, regime lookback 8/16/24), full-window PnL and
rolling excess vs BH across all 22×5 rolls:

| Version | Neighbourhood full mean | Median | Min | Roll beat BH | Mean roll excess |
|---|---:|---:|---:|---:|---:|
| A. Original | +338 | +365 | −416 | 106/110 | +524 |
| B. Flat 24% | +486 | +595 | −502 | 105/110 | +570 |
| C. Ens6/8/12 top5 reg75 | +367 | +454 | −260 | 105/110 | +524 |
| D. Chosen ens4–12 top6 reg75 | +405 | +481 | −251 | 105/110 | +538 |

Rebalance-phase sensitivity (first rebalance offset 0–7 bars, R8):
full-window mean A −84, B −115, C −55, D ≈ 0; rolling beat-BH
A 34/40, B 33/40, C 35/40, D 36/40. Honest residual fragility: the
8h rebalance phase is the main dev-fitted element in every version —
the ensemble softens lookback/top-N/regime sensitivity (neighbourhood
min and phase mean are best for D) but does not cure phase dependence,
and staggering the rebalance to hedge phase made results worse
(fees + signal decay, table above). Expected final outcome therefore
remains a wide distribution; beating BH is plausible (cash drag works
for us in a down window, 75%-regime keeps most rebound exposure in an
up window) but a top-10 paid place (0.44% share) is not the base case.

### Selection

All dip versions beat BH 5/5, so selection used worst-window tail,
neighbourhood/phase robustness, and rebound exposure. B (flat) has the
best dev PnL and mean excess but the worst tail (−276), highest DD
(5.2%), single-lookback fragility and the worst phase mean (−115).
A has the best worst roll (−137) but keeps the reviewer's two faults:
single L8 and regime halving that cuts rebound upside. D keeps
mean excess close to B (+586 vs +645), a materially better tail than
B/C (−170), lower DD (3.2%), six-name/five-horizon diversification,
only a 25% regime trim, and the least fragile neighbourhood/phase
profile. `main.py` and README were updated to D; protocol smoke test
(72 and 136 bars, plus a 12-bar warm-up variant) replies cleanly with
buy orders from the second rebalance step as designed.
