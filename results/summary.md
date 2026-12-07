# Kết quả bước 3

| run | contract | mode | pass^1 | pass^k | format | prompt tok/call | tok/solved | label |
|---|---|---|---|---|---|---|---|---|
| base-tool-zero | tool | zero | 0.18 | 0.15 | 1.00 | 946 | 9397 | live |
| base-tool-few | tool | few | 0.38 | 0.35 | 1.00 | 1920 | 10588 | live |
| base-sql-few | sql | few | 0.35 | 0.15 | 0.63 | 471 | 1440 | live |
| adapted-tool-zero | tool | zero | 1.00 | 1.00 | 1.00 | 1037 | 3052 | live |
| adapted-sql-few | sql | few | 0.32 | 0.15 | 0.88 | 471 | 1613 | live |

```json
{
 "trained_contract": "tool",
 "best_base_prompt": "few",
 "k": 3,
 "pass_k": {
  "base_best": 0.35,
  "adapted": 1.0
 },
 "tokens_per_solved": {
  "base_best": 10588,
  "adapted": 3052
 },
 "regression": {
  "contract": "sql",
  "base": 0.15,
  "adapted": 0.15,
  "delta": 0.0
 }
}
```
