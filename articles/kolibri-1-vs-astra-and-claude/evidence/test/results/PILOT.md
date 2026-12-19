# European LLM pilot · 14 December 2026

**All 12 metered requests completed.** Seven models returned exactly the requested JSON. Four more got the arithmetic right and added formatting or commentary. One gave the wrong numbers. A separate free FLUNG response is recorded below.

The [Croatian task P1](../tasks.json) asked for the cancellation rates for April (6 of 120) and May (12 of 150) and their difference in percentage points. The expected answer was `{"travanj_pct":5,"svibanj_pct":8,"razlika_pb":3}`. We accept equivalent numbers such as `5.0`, different whitespace and different property order.

## One request per model

Rows are grouped by score, then ordered by elapsed time. Times include the gateway and network. These are single observations from two runs, so they cannot establish a typical speed or an overall winner. USD estimates use the planned list prices and reported token counts.

| Model and saved response | Score / 2 | Seconds | Input tokens | Output tokens | Estimated USD | Result |
|---|---:|---:|---:|---:|---:|---|
| [Claude Fable 5.2](A262.json) | 2 | 0.905 | 121 | 37 | 0.00244800 | Exact JSON |
| [GPT-6.3 Astra](A272.json) | 2 | 1.211 | 86 | 24 | 0.00164800 | Exact JSON |
| [Bielik 11B v3.2](A270.json) | 2 | 1.478 | 1,156 | 41 | 0.00047880 | Exact JSON |
| [Bienenelfe 1.1](A266.json) | 2 | 1.720 | 145 | 149 | 0.00017570 | Exact JSON |
| [Mistral Large 4](A273.json) | 2 | 1.747 | 96 | 178 | 0.00048510 | Exact JSON |
| [Bienenelfe 1 / Kolibri-1](A261.json) | 2 | 4.826 | 120 | 190 | 0.00012560 | Exact JSON |
| [Apertus 1.5 70B](A271.json) | 2 | 9.346 | 153 | 42 | 0.00024810 | Exact JSON |
| [Ministral 3 8B](A263.json) | 1 | 0.723 | 94 | 40 | 0.00002211 | Markdown code fence |
| [Mistral Small 4](A267.json) | 1 | 0.945 | 106 | 41 | 0.00004455 | Markdown code fence |
| [Ministral 3 14B](A269.json) | 1 | 1.261 | 94 | 46 | 0.00003080 | Markdown code fence |
| [ALIA 40B Instruct 2601](A268.json) | 1 | 20.414 | 83 | 641 | 0.00040950 | Extra text and Markdown |
| [Apertus 8B Instruct](A265.json) | 0 | 2.069 | 152 | 86 | 0.00003240 | Reported 4.918% for April and a 3.082-point increase |

**Free demo.** [FLUNG 8B](../flung_p1.json) received 0/2 on 13 December. It returned expressions in place of numerical values. Its 4.357 seconds include the demo queue and visualization. The demo reported 61 output tokens and no input count.

**Scoring.** The runner awarded two points for exact matches. The six remaining answers, including FLUNG, were reviewed with model identities visible. A correct calculation with extra formatting earned one point. Wrong or missing values earned zero. [Review notes](reviewed.json) link those grades to the original response hashes. The [scores](scores.tsv) and [measurements](measurements.tsv) contain 13 completed rows and 377 pending rows each.

## Cost and continuation

The 12 calls used 2,406 input and 1,515 output tokens. Estimated list-price usage was **$0.006149** across Opper ($0.005389) and Public AI ($0.000759), before fees, taxes or discounts. The total uses unrounded amounts. The providers' billing records determine the final charge.

The first run paused after nine successful calls. Bielik reported 1,156 input tokens against a reserve of 500. The second run sent only Apertus 1.5 70B, GPT-6.3 Astra and Mistral Large 4. No pilot prompt was repeated. The runner now reserves 1,656 input tokens for Bielik, keeps 500 for the other models and retains the $4 estimated spending limit.

The remaining 348 metered calls are estimated at **$1.21** with typical usage or **$2.93** under the higher usage assumptions. These are planning estimates, not spending guarantees. The remaining 29 FLUNG calls use the free quota. Both phases are pending.
