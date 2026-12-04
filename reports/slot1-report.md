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

## S5: hand loop and LangChain

| Folder | Branch | Stop | Steps | Calls (errors) | USD | Covered | Fixed |
|---|---|---|---|---|---|---|---|
| s5-hand | feat/coupon-stacking | done | 2 | 1 (0) | 0.00253 | 4/4 | 0 |
| s5-hand | feat/review-moderation | done | 2 | 1 (0) | 0.00372 | 7/7 | 0 |
| s5-hand | fix/stock-race | done | 2 | 1 (0) | 0.00252 | 4/4 | 0 |
| s5-langchain | feat/coupon-stacking | done | 3 | 3 (0) | 0.00440 | 4/4 | 0 |
| s5-langchain | feat/review-moderation | done | 2 | 1 (0) | 0.00359 | 7/7 | 0 |
| s5-langchain | fix/stock-race | done | 2 | 1 (0) | 0.00238 | 4/4 | 0 |

## S6: the bill, two model choices and unseen branches

| Folder | Branch | Stop | Steps | Calls (errors) | USD | Covered | Fixed |
|---|---|---|---|---|---|---|---|
| s6-reader | feat/coupon-stacking | done | 2 | 1 (0) | 0.00246 | 4/4 | 0 |
| s6-reader | feat/review-moderation | done | 2 | 1 (0) | 0.00377 | 7/7 | 0 |
| s6-reader | fix/stock-race | done | 2 | 1 (0) | 0.00250 | 4/4 | 0 |
| s6-split | feat/coupon-stacking | done | 2 | 1 (0) | 0.00651 | 4/4 | 0 |
| s6-split | feat/review-moderation | output cap reached | 2 | 1 (0) | 0.02258 | 0/7 | 0 |
| s6-split | fix/stock-race | done | 2 | 1 (0) | 0.00759 | 4/4 | 0 |
| s6-unseen | feat/gift-cards | done | 3 | 5 (0) | 0.00901 | 11/12 | 0 |
| s6-unseen | feat/shipping-zones | done | 4 | 3 (0) | 0.00486 | 2/2 | 0 |
| app | feat/shipping-zones | done | 4 | 3 (0) | 0.00455 | 2/2 | 0 |
