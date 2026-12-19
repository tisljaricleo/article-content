# What 33 cents bought us in a test of Kolibri-1, Astra and Claude

*Five rounds, 720 metered API calls and an estimated $2.97 to find out how well European language models handle everyday work in Croatian.*

Kolibri-1 quoted €8 for a journey arriving at 09:10. It got the cheapest fare and arrival time exactly right. Then it put our passenger on a connection that broke the timetable rules.

We’d given the model a timetable in Croatian and asked it to find the cheapest valid route. Every transfer needed at least six minutes. Here’s the entire answer from round 2, saved as `B074`. The field `put` lists the legs of the journey, and `dolazak` gives the arrival time.

```json
{"put":["A","C","F"],"eur":8,"dolazak":"09:10"}
```

Leg C arrived at 08:42. Leg F left at 08:47. The proposed route also cost €9 once we applied the discounts. Kolibri had attached the right price and arrival time to the wrong journey.

On a second run with a higher token limit, it returned this answer, saved as `C038`.

```json
{"put":["B","F"],"eur":8,"dolazak":"09:10"}
```

This time the passenger had 17 minutes to change. The API took 31 seconds to respond. GPT-6.3 Astra found the same route in 1.89 seconds (`D038`).

That little timetable captures the decision I wanted to make. How much money could we save with a European model, how long would we wait, and which mistakes would get through our checks?

## The result I’d use to choose a model

We started with ten European models and two reference models. Four went on to the more demanding tests. Across rounds 3–5, each of the four received the same 60 distinct prompts with an allowance of 8,192 output tokens per call. Forty-eight prompts were in Croatian and twelve in English.

**Kolibri-1 cost about seven US cents for the entire set.** On 49 of the 60 prompts, Kolibri-1, GPT-6.3 Astra and Claude Fable 5.2 all earned both available content points.

![Content scores out of 120 and estimated cost for 60 calls. Kolibri-1 scored 108 for $0.071, Astra 116 for $0.398, Claude 118 for $1.295 and Mistral Large 4 98 for $0.318.](Kolibri-EN.png)

Kolibri cost **82.1% less than Astra**, a difference of **$0.327** across 60 calls. It cost **94.5% less than Claude** and scored ten points lower out of 120. We calculated those percentages before rounding the dollar amounts.

For someone building a product, two more questions matter. How often can you use the first answer exactly as requested? How long does the user wait? We counted a full pass when the reply met both content requirements and followed the format instruction.

| Model | Content / 120 | All checks / 60 | Median wait | Estimated cost for 60 calls |
|---|---:|---:|---:|---:|
| Kolibri-1 | 108 | 49 | 13.08 s | $0.0711 |
| GPT-6.3 Astra | 116 | 55 | 2.82 s | $0.3984 |
| Claude Fable 5.2 | 118 | 34 | 4.12 s | $1.2954 |
| Mistral Large 4 | 98 | 40 | 14.68 s | $0.3182 |

Astra passed every check on eight tasks that Kolibri missed. Kolibri passed two that Astra missed. That’s a net gain of six for Astra, plus a difference of just over ten seconds in the median wait.

Claude earned the highest content score. Its 34 full passes took a little more digging.

## Claude got every JSON value right. Why could we use only 12 replies?

On 32 of the 60 prompts we asked for JSON alone. We used ordinary text prompts. We didn’t enforce a schema through the API, retry an answer or clean it up before scoring.

| Model | Correct values / 32 | Correct and ready to use / 32 |
|---|---:|---:|
| GPT-6.3 Astra | 31 | 31 |
| Kolibri-1 | 28 | 27 |
| Mistral Large 4 | 27 | 23 |
| Claude Fable 5.2 | 32 | 12 |

One task asked for the overlap between two services’ outages. All four calculated 47 minutes of simultaneous downtime across eight episodes. Claude showed how it merged the intervals and added up the overlaps, then supplied the correct JSON. A person checking the arithmetic might appreciate that explanation. A program expecting a JSON object encounters the word “Service” first.

You can compare Claude’s `E115` with Kolibri’s `E116`. Both earned two content points. Only the second passed the format check.

How much would a small cleanup step have helped? After scoring, we tried removing one pair of Markdown code fences when they enclosed the entire reply. That recovered four more correct Claude answers, taking it from 12 to 16 out of 32. We kept the original grades.

The timetable shows the opposite problem. A parser happily accepts a five-minute connection. To catch it, the application needs to check the timetable.

## Where Kolibri held up in Croatian

On the 48 Croatian prompts, Kolibri earned **91/96** content points, Astra **94/96** and Claude **95/96**. Mistral scored **81/96**.

These included correcting a misleading museum headline, resolving conflicting procurement rules and identifying which figures a signed report actually supported. The twelve English prompts covered different problems, so a difference in scores between the languages could just reflect task difficulty.

The most useful distinction for me was the kind of work.

| Content by task group | Kolibri-1 | Astra | Claude | Mistral |
|---|---:|---:|---:|---:|
| Writing and translation | 19 | 19 | 20 | 16 |
| Documents | 19 | 20 | 20 | 19 |
| Research and evidence | 18 | 18 | 18 | 13 |
| Logic and calculation | 15 | 19 | 20 | 16 |
| Data processing | 20 | 20 | 20 | 20 |
| Short code and SQL | 17 | 20 | 20 | 14 |

Each row covers ten prompts worth 20 points. **Seven of the eight points separating Kolibri from Astra came from logic and code.** Those two groups also accounted for eight of Kolibri’s ten missing points relative to Claude.

On one scheduling problem, Kolibri found the maximum score of 39 and two schedules that achieved it. A third schedule also scored 39 and finished earlier. Missing that one possibility changed the winning recommendation. The three replies are easy to compare in `E109`, `E110` and `E111`.

## How we got from 12 models to four

We ran the experiment on 13–14 December 2026. We chose models developed by European teams, including Switzerland, that we could reach through an API. That tells you where the teams were based. It says nothing about where your data would be processed.

We used Opper and Public AI for the initial comparison. All four finalists ran through Opper. The saved model catalogue pairs the route `munito/bienenelfe-1` with the engine identifier `aleph-alpha/kolibri-1`. That’s the model we call Kolibri-1 here. Bienenelfe 1.1 was a separate entry.

Each set had 30 questions across six groups, with four Croatian prompts and one English prompt in each group. We built three sets for a total of 90 distinct questions. We varied model order and sent each prompt on its own, without chat history, web search or tools. The four finalists used the low reasoning setting. Providers can interpret that setting differently.

### Round 1 · Which European models should we test further?

We started with a pilot. Each model had to calculate how a cancellation rate changed from 6 in 120 departures to 12 in 150. We wanted 5%, 8% and a change of three percentage points, returned as JSON. We counted that first call among the 30 short prompts for each of 12 models. At this stage the two-point score combined content and compliance with the instructions.

| Model | Combined score / 60 | Token cutoffs / 30 |
|---|---:|---:|
| GPT-6.3 Astra | 60 | 0 |
| Claude Fable 5.2 | 57 | 0 |
| Bienenelfe 1 (Kolibri-1) | 54 | 0 |
| Mistral Large 4 | 49 | 1 |
| Bienenelfe 1.1 | 36 | 1 |
| Apertus 1.5 70B | 33 | 0 |
| Mistral Small 4 | 31 | 0 |
| Ministral 3 14B | 27 | 0 |
| Ministral 3 8B | 26 | 0 |
| Bielik 11B v3.2 Instruct | 25 | 0 |
| Apertus 8B Instruct | 12 | 0 |
| ALIA 40B Instruct 2601 | 10 | 17 |

Kolibri led the European entries and returned correct, directly usable JSON on all nine tasks that required it. We took Kolibri and Mistral Large 4 forward alongside Astra and Claude. We also saved four FLUNG 8B demo replies. The available quota ran out, so we excluded that partial sample from the ranking.

### Round 2 · Harder questions exposed a problem with the test

We kept the 1,024-token ceiling and introduced 30 harder questions. From here on, we awarded one point for each of two content checks and recorded format independently. A full pass required all three. We kept the first round out of the later content totals.

Astra and Claude each scored 58/60. Kolibri scored 50. Mistral scored 26 and ran out of tokens 16 times.

Looking only at the 14 questions all four finished, Mistral and Astra tied at 26/28. That subset may favour easier questions, but the result gave us a reason to retest the limit.

### Rounds 3 and 4 · The same questions with more room to finish

In round 3 we repeated the 30 prompts for the two European finalists, changing the output allowance to 8,192 tokens. In round 4 we did the same for Astra and Claude. The four-way report reuses the European replies from round 3. We counted each call once.

| Model | Content at 1,024 | Content at 8,192 | Cutoffs before → after |
|---|---:|---:|---:|
| Kolibri-1 | 50/60 | 56/60 | 1 → 0 |
| Mistral Large 4 | 26/60 | 51/60 | 16 → 0 |
| GPT-6.3 Astra | 58/60 | 57/60 | 0 → 0 |
| Claude Fable 5.2 | 58/60 | 58/60 | 0 → 0 |

Mistral gained 26 points on the questions it had previously failed to finish and lost one on the rest. Kolibri gained all six of its extra points on questions it had already finished. The timetable was one of them. With one attempt per setting, we can’t separate the effect of the larger allowance from variation between runs.

### Round 5 · Could they do it again on new problems?

All four received 30 fresh challenges at the same 8,192-token limit. We added conflicting document revisions, overlapping service outages, scheduling constraints and a coding task that required keeping memory use low.

| Model | Content / 60 | All checks / 30 | Estimated cost |
|---|---:|---:|---:|
| Claude Fable 5.2 | 60 | 18 | $0.8863 |
| GPT-6.3 Astra | 59 | 29 | $0.2456 |
| Kolibri-1 | 52 | 24 | $0.0493 |
| Mistral Large 4 | 47 | 21 | $0.2106 |

Mistral reached the limit on two scheduling questions and the final JavaScript task. The other three models finished every reply. Kolibri’s median wait rose from 6.59 seconds on the previous set to 21.01 seconds on this one. I’d want to measure that on my own workload before promising a response time.

## What the $2.97 covers

The gateways reported token usage. We multiplied input and output counts by the prices saved at the time of each test. The estimates include cutoffs and billed reasoning tokens where applicable. They exclude fees, discounts, taxes and the cost of reviewing or fixing answers. The budget guard checked the maximum estimated cost of the next request before sending it.

| Round | New metered calls | Estimated cost |
|---|---:|---:|
| 1 | 360 | $0.2515 |
| 2 | 120 | $0.6347 |
| 3 | 60 | $0.1295 |
| 4 | 60 | $0.5618 |
| 5 | 120 | $1.3919 |
| **Total** | **720** | **$2.9695** |

A price per million tokens alone would have given us a misleading estimate. In the matched 60 calls, Kolibri used 122,027 output tokens and Astra used 7,098. The recorded output rates were $0.56 and $40 per million respectively. Kolibri’s lower rate absorbed a great deal of extra generation.

## What I’d use tomorrow

For a nightly job that reconciles records, I’d start with **Kolibri-1** and check the results against the source data. All four models scored 20/20 on data processing, and Kolibri passed the format check on all ten of those answers.

For an interactive application, I’d start with **Astra**. Paying another 33 cents over 60 calls looks reasonable when it saves users that much waiting and gives the application six more first-pass successes.

For a report that someone will read and challenge, I’d try **Claude**. It caught the most content requirements, and its habit of showing calculations can help a reviewer. For a JSON pipeline, I’d first test how it behaves with an enforced schema.

My next experiment would measure the cost of getting a *verified* answer. I’d send a batch to Kolibri, run explicit checks and pass failed cases to Astra. The important measurement would be how many wrong answers slip through those checks. The €8 journey is the first one I’d put in that test.

## How to check the results

This was a small exploratory benchmark. We used one attempt per model, prompt and setting. A script checked exact matches. An AI assistant graded the remaining replies against criteria written before the runs. The review screen hid model names except during the pilot. We inspected code without executing it. A cutoff earned zero and counted towards cost. We measured median wait times on completed calls, including network and gateway latency.

The [five-round evidence archive](../European-LLM-evidence-R1-R5.zip) contains all 720 metered attempts, the four FLUNG demos, prompts, scoring criteria, review notes, scripts and reports. The [SHA-256 checksum](../European-LLM-evidence-R1-R5.zip.sha256) lets readers compare their copy with this release.

After extracting the archive, open `index.html` and search for `B074` or `C038` to inspect the two journeys. Run `python3 -B verify.py` in the extracted folder to check the saved records and reports offline.

To reproduce the 60-prompt comparison, run `python3 -B compare.py --json` from the folder containing the [companion script](compare.py). It reads the original ZIP in the parent folder. It matches the full prompt text because the question numbers repeat across sets. Neither script makes API calls.

The checks establish internal consistency. Independent confirmation of the calls and charges would require provider records. Readers can examine the scoring decisions and decide which ones they would change.
