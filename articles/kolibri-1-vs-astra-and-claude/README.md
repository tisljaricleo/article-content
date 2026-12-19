# Kolibri-1 vs. Astra and Claude

**[Pročitaj članak na hrvatskom](Publication/Medium-Kolibri-1-HR.md)** · **[Read the article in English](Publication/Medium-Kolibri-1.md)**

Na 48 zadataka na hrvatskom Kolibri-1 osvojio je 91 od 96 bodova za sadržaj, Astra 94, Claude 95, a Mistral Large 4 ukupno 81. Sva četiri modela dobila su i 12 zadataka na engleskom. Rezultati i procijenjeni troškovi u tablici obuhvaćaju svih 60 zadataka.

We compared four models on the same 60 prompts, 48 in Croatian and 12 in English. Each response could earn two content points. A full pass also required the requested format. Each model had one attempt per prompt at the 8,192-token limit.

| Model | Content / 120 | All checks / 60 | Median wait | Estimated cost for 60 calls |
|---|---:|---:|---:|---:|
| Kolibri-1 | 108 | 49 | 13.08 s | $0.0711 |
| GPT-6.3 Astra | 116 | 55 | 2.82 s | $0.3984 |
| Claude Fable 5.2 | 118 | 34 | 4.12 s | $1.2954 |
| Mistral Large 4 | 98 | 40 | 14.68 s | $0.3182 |

The table combines rounds 3–5. It counts each original call once. Median times cover completed replies. Cost estimates include attempts that reached the token limit.

[Download the publication kit](https://raw.githubusercontent.com/tisljaricleo/article-content/main/articles/kolibri-1-vs-astra-and-claude/Kolibri-1-publication-kit.zip) · [Croatian LinkedIn post](Publication/LinkedIn-HR.txt) · [Grafika na hrvatskom](Publication/Kolibri-HR.png) · [English graphic](Publication/Kolibri-EN.png)

## Explore the five rounds

The full study covers 720 metered API calls and four separate FLUNG demos. Round 1 combined content and format in one grade. Later rounds scored them separately.

The Excel links download each workbook. To explore the interactive HTML reports, [download the evidence archive](https://raw.githubusercontent.com/tisljaricleo/article-content/main/articles/kolibri-1-vs-astra-and-claude/European-LLM-evidence-R1-R5.zip), extract it and open `index.html`.

| Round | New metered calls | What changed | Reports |
|---|---:|---|---|
| 1 | 360 | Ten European models, Astra and Claude answered 30 short questions. | [Excel](https://raw.githubusercontent.com/tisljaricleo/article-content/main/articles/kolibri-1-vs-astra-and-claude/evidence/reports/Usporedba-LLM.xlsx) · [HTML](evidence/reports/Comparison.html) |
| 2 | 120 | Four models took on 30 harder questions at 1,024 output tokens. | [Excel](https://raw.githubusercontent.com/tisljaricleo/article-content/main/articles/kolibri-1-vs-astra-and-claude/evidence/reports/Round-2.xlsx) · [HTML](evidence/reports/Round-2.html) |
| 3 | 60 | Kolibri-1 and Mistral repeated round 2 at 8,192 tokens. | [Excel](https://raw.githubusercontent.com/tisljaricleo/article-content/main/articles/kolibri-1-vs-astra-and-claude/evidence/reports/Round-3.xlsx) · [HTML](evidence/reports/Round-3.html) |
| 4 | 60 | Astra and Claude repeated the same questions at 8,192 tokens. The report includes the European answers from round 3. | [Excel](https://raw.githubusercontent.com/tisljaricleo/article-content/main/articles/kolibri-1-vs-astra-and-claude/evidence/reports/Round-4.xlsx) · [HTML](evidence/reports/Round-4.html) |
| 5 | 120 | All four models answered 30 new questions at 8,192 tokens. | [Excel](https://raw.githubusercontent.com/tisljaricleo/article-content/main/articles/kolibri-1-vs-astra-and-claude/evidence/reports/Round-5.xlsx) · [HTML](evidence/reports/Round-5.html) |

- [Model totals](evidence/summary.csv) and [all 724 observations](evidence/observations.jsonl)
- [Model IDs and prices](evidence/test/models.json), [round 1 questions](evidence/test/tasks.json), [rounds 2–4 questions](evidence/test/round2_tasks.json) and [round 5 questions](evidence/test/round5_tasks.json)
- [Scoring rules and evidence guide](evidence/README.md) and [bilješke o istraživanju](evidence/NOTES.md)
- [Analysis script](Publication/compare.py) and [verification script](evidence/verify.py)

For a quick check, compare the two journeys in the article. The [first reply](evidence/test/results/round2/B074.json) left only five minutes for a six-minute transfer. The [second reply](evidence/test/results/round3/C038.json) gave the passenger 17 minutes.

## Verify the results offline

[Download the evidence ZIP](https://raw.githubusercontent.com/tisljaricleo/article-content/main/articles/kolibri-1-vs-astra-and-claude/European-LLM-evidence-R1-R5.zip) · [SHA-256 checksum](European-LLM-evidence-R1-R5.zip.sha256)

Extract the evidence ZIP and open `index.html` to search the saved answers and open the interactive reports. Run `python3 -B verify.py` from the extracted folder to verify the file hashes, grades, token counts, costs and reports.

If you cloned this repository, run both commands from this article folder with Python 3.9 or later.

```sh
python3 -B evidence/verify.py
python3 -B Publication/compare.py --json
```

Both commands work offline without API keys. The first checks the saved records. The second reproduces the article’s 60-prompt comparison from the original ZIP. The checks establish internal consistency. Independent confirmation of billing requires provider records.

[All articles](../../)
