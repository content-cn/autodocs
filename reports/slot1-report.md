| Session | Model | Steps | Input tokens | Output tokens | Cost (USD) | Stop |
|---|---|---|---|---|---|---|
| S1 | gemini-3.5-flash-lite | 1 | 2,485 | 14 | 0.00078 | done |
| S2 | gemini-3.5-flash-lite | 3 | 876 | 122 | 0.00057 | done |
| S2 | gemini-3.5-flash-lite | 2 | 502 | 65 | 0.00031 | done |
| S2 | gemini-3.5-flash-lite | 3 | 792 | 85 | 0.00045 | done |

## S3: the output contract (gemini-3.5-flash-lite)
| Branch | Steps | Tool calls | Input | Output | Cost (USD) | Covered |
|---|---|---|---|---|---|---|
| feat/coupon-stacking | 2 | 1 | 3,591 | 566 | 0.00249 | 4/4 |
| feat/review-moderation | 2 | 1 | 5,613 | 789 | 0.00366 | 7/7 |
| fix/stock-race | 3 | 3 | 9,207 | 621 | 0.00431 | 4/4 |

## S4: the run survives failures

| Folder | Branch | Stop | Steps | Calls (errors) | USD | Covered | Fixed |
|---|---|---|---|---|---|---|---|
| runs | chore/reports-refactor | done | 3 | 3 (0) | 0.00283 | 2/2 | 1 |
| s4-fail-first | feat/coupon-stacking | done | 5 | 6 (1) | 0.00602 | 4/4 | 0 |
| s4-fail-every | feat/coupon-stacking | done | 3 | 2 (2) | 0.00098 | 0/4 | 0 |
| s4-low-budget | feat/review-moderation | done | 2 | 1 (0) | 0.00365 | 7/7 | 0 |
| s4-tiny-budget | fix/stock-race | token budget of 2,000 spent | 2 | 2 (0) | 0.00128 | 0/4 | 0 |
