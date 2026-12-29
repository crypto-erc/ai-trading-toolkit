# AI-Assisted Trading Research Methodology (2026)

A practical framework for using AI agents to research, build, and validate trading
strategies **without fooling yourself**.

## 1. Start with a falsifiable edge, not a chart pattern
Write down in one sentence: *what market inefficiency are you capturing, and why does it persist?*
If you cannot explain who is on the other side of your trade, you have a coin flip.

## 2. Data hygiene (where most AI-generated strategies fail)
- **No lookahead bias**: indicators must only use data available at bar close.
- **No survivorship bias**: include delisted/failed assets when screening.
- **Out-of-sample split**: fit on 60% of data, validate on the remaining 40% untouched.
- **Costs first**: model taker fees + slippage + spread *before* optimizing parameters.

## 3. Risk model before entry logic
- Risk a fixed fraction of equity per trade (0.5%–1%).
- Size from stop distance: `qty = equity * risk_pct / abs(entry - stop)`.
- Define stop, target, and time-stop *before* clicking buy.
- Track **expectancy** `E = win_rate * avg_win_R - (1 - win_rate) * avg_loss_R`; only trade E > 0.

## 4. Use AI where it actually helps
| Task | Good AI prompt | Don't ask AI to |
|---|---|---|
| Hypothesis generation | "List 5 testable market inefficiencies for BTC 1h with a cited mechanism" | "Predict tomorrow's price" |
| Code generation | "Write a vectorized backtest with 0.05% fee and 0.02% slippage, no lookahead" | "Guarantee profitable params" |
| Parameter sanity | "Which of these 20 parameters are likely overfit on 500 bars?" | "Optimize until Sharpe > 3" |
| Journal review | "Find behavioral patterns in my CSV: do I cut winners early?" | "Tell me when to enter" |

## 5. Validation checklist
- [ ] Strategy has a written, economic rationale
- [ ] Costs included; results still positive after 2× fees
- [ ] Out-of-sample and walk-forward results reported
- [ ] At least 30 trades (ideally 100+) for statistical meaning
- [ ] Max drawdown within your tolerance
- [ ] Live paper-trading / sandbox run matches backtest within tolerance

## Included tools
- `calculator.html` — position size, R:R, expectancy, Kelly, local trade journal + CSV export
- `backtest.py` — public Binance klines, EMA+RSI example, fees/slippage, metrics + trades.csv
- `bytex-starter-pack/` — validated V2 JSON strategy + TEMA indicator test pattern
