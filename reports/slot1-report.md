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
