# Benchmark results

25 questions · generator = MODEL_STRONG (`gpt-6.2-sol`) · judge = same model, judge cost excluded

prices (USD per 1M tokens in / out, as recorded per row): strong 2 / 10 · fast 2 / 10

| system | accuracy | gold-page recall | latency (s) | LLM calls | tokens in / out | cost / q (USD) | errors |
|---|---|---|---|---|---|---|---|
| closed_book | 30% | 0% | 5.10 | 1.0 | 67 / 43 | 0.0006 | 0 |
| flat | 84% | 93% | 12.07 | 1.0 | 1132 / 51 | 0.0028 | 0 |
| agentic | 90% | 92% | 10.20 | 2.3 | 2586 / 88 | 0.0061 | 0 |
| wiki | 72% | 98% | 4.58 | 1.0 | 1755 / 52 | 0.0040 | 0 |
| graph | 74% | 89% | 4.39 | 1.0 | 2625 / 42 | 0.0057 | 0 |
| hybrid | 86% | 98% | 4.58 | 1.0 | 2734 / 55 | 0.0060 | 0 |

## Accuracy by question type

| type | closed_book | flat | agentic | wiki | graph | hybrid |
|---|---|---|---|---|---|---|
| aggregation (n=2) | 0% | 75% | 100% | 25% | 75% | 75% |
| conflict (n=1) | 0% | 50% | 50% | 100% | 50% | 100% |
| cross_component (n=3) | 33% | 67% | 67% | 50% | 50% | 67% |
| multi_hop (n=4) | 38% | 88% | 88% | 88% | 50% | 88% |
| single_hop (n=13) | 31% | 88% | 96% | 73% | 85% | 88% |
| unanswerable (n=2) | 50% | 100% | 100% | 100% | 100% | 100% |

## One-off indexing cost

| index | LLM calls | tokens in / out | LLM time (s) | cost (USD) |
|---|---|---|---|---|
| wiki | 132 | 241034 / 63437 | 1671.1 | 1.116438 |
| graph | 110 | 147055 / 51421 | 1569.9 | 0.80832 |

## Per-question scores

| id | type | closed_book | flat | agentic | wiki | graph | hybrid |
|---|---|---|---|---|---|---|---|
| q01 | single_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q02 | single_hop | 0.5 | 1.0 | 1.0 | 0.0 | 1.0 | 1.0 |
| q03 | single_hop | 0.5 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q04 | single_hop | 0.5 | 1.0 | 1.0 | 0.5 | 1.0 | 1.0 |
| q05 | single_hop | 1.0 | 1.0 | 1.0 | 0.0 | 1.0 | 1.0 |
| q06 | multi_hop | 0.5 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q07 | aggregation | 0.0 | 0.5 | 1.0 | 0.5 | 0.5 | 0.5 |
| q08 | single_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q09 | cross_component | 0.5 | 0.5 | 0.5 | 0.0 | 0.5 | 0.5 |
| q10 | cross_component | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q11 | conflict | 0.0 | 0.5 | 0.5 | 1.0 | 0.5 | 1.0 |
| q12 | single_hop | 0.0 | 0.5 | 0.5 | 0.5 | 0.5 | 0.5 |
| q13 | single_hop | 0.0 | 0.5 | 1.0 | 1.0 | 1.0 | 1.0 |
| q14 | cross_component | 0.5 | 0.5 | 0.5 | 0.5 | 0.0 | 0.5 |
| q15 | single_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q16 | single_hop | 0.5 | 0.5 | 1.0 | 1.0 | 0.5 | 0.5 |
| q17 | multi_hop | 0.5 | 1.0 | 1.0 | 1.0 | 0.0 | 1.0 |
| q18 | multi_hop | 0.0 | 0.5 | 0.5 | 0.5 | 0.0 | 0.5 |
| q19 | single_hop | 0.5 | 1.0 | 1.0 | 1.0 | 0.0 | 0.5 |
| q20 | single_hop | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q21 | aggregation | 0.0 | 1.0 | 1.0 | 0.0 | 1.0 | 1.0 |
| q22 | single_hop | 0.5 | 1.0 | 1.0 | 0.5 | 1.0 | 1.0 |
| q23 | multi_hop | 0.5 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q24 | unanswerable | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| q25 | unanswerable | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

Prices come from PRICE_* in .env at run time (placeholders unless you set them); indexing cost is priced when the index is built. Latency = max(wall time, recorded LLM time): cache hits replay the original call latency.
