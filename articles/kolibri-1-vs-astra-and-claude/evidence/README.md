# European language models · Evidence for five benchmark rounds

Open **index.html** after extracting the ZIP to browse the responses offline. Search for an ID such as E001, a task ID such as L3, a model or a phrase. The reader shows the prompt, answer, scoring criteria and a link to the source record. The individual reports are in **reports/**. Workbooks contain formulas with saved results. No password or API key is needed.

## What this archive establishes

The files document observed responses, timing, billed token counts as reported to the client, estimated charges, and the decisions used in the published tables. An independent Python script checks the stored outputs against the keys, checks the linked review decisions, recalculates totals and cross-checks the HTML and workbook records. Anyone can inspect the responses and disagree with a mark.

These are client-side records. A checksum can show that copies are identical to a published release. A person who controls the source files can also generate new checksums. There is no provider signature, provider-issued invoice or independent timestamp in the package. To establish independent provenance, a provider would need to corroborate the calls. No exact repeat of a stochastic model response is guaranteed.

## Count original calls once

| Round | Prefix | New records | Output allowance | Coverage |
|---|---|---:|---:|---|
| 1 | A | 364 | 1,024 | 12 models × 30 questions plus four separate FLUNG demos |
| 2 | B | 120 | 1,024 | Four models × 30 new, harder questions |
| 3 | C | 60 | 8,192 | Mistral Large 4 and Kolibri-1, same questions as Round 2 |
| 4 | D | 60 | 8,192 | GPT-6.3 Astra and Claude Fable 5.2, same questions as Round 2 |
| 5 | E | 120 | 8,192 | All four models × 30 new challenge questions |

There are **724 unique records**, of which 720 are metered. The pilot is part of the Round 1 totals. FLUNG is an unmetered demonstration and does not enter the 12-model ranking. Its pilot A264 was saved in `test/flung_p1.json`, the other three demos alongside the metered records. Placeholder rows in the first workbook are unsent. The first report combines format and content into a single score. Later reports separate them.

The Round 3 comparison displays B and C observations. The Round 4 comparison displays C and D observations. These earlier observations remain the same original calls. The per-round files in this archive use the round that placed the call. IDs for questions such as H1 are only meaningful with the right question bank. The questions change between rounds 1 and 2 and again for round 5.

## Verify without an API account

1. Extract the entire ZIP. To verify your copy, first compare the SHA-256 digest of the original ZIP with a value obtained separately. On macOS use `shasum -a 256 European-LLM-evidence-R1-R5.zip`. On Linux use `sha256sum European-LLM-evidence-R1-R5.zip`. In PowerShell use `Get-FileHash -Algorithm SHA256 European-LLM-evidence-R1-R5.zip`.
2. In the extracted directory containing `verify.py`, run `python3 -B verify.py`. On Windows use `py -3 -B verify.py`. This requires Python 3.9+ and no third-party libraries. It needs no network connection. You can review this standalone file before running it. It does not import the API runners or execute submitted code.
3. The script checks the SHA-256 manifest, the deterministic request schedules, route identifiers, versions, available request hashes, grade links and reported usage. It recalculates costs from the stored list prices. It compares the data exports and checks scores in the Excel and HTML reports. An error returns a nonzero exit code.
4. To audit the decisions, locate a response ID in `observations.jsonl` or the reader, find the original question and the recorded review, and apply the checks yourself. Each check is all or nothing. The script verifies review links and scores, not the correctness of subjective judgments.

## What was measured

Each call sent one prompt, without conversation history, a tool or the answer key. Model order varied by task. The four models in Rounds 2–5 used the same low reasoning setting, with each route's own interpretation. The output allowance includes billed reasoning where applicable. Wall-clock response time includes network and gateway time. Each model received each question once per round. Different languages cover different tasks. This is an exploratory comparison with no replication within a round.

Round 1 uses a two-point combined score according to `core` and `extra`. In Rounds 2–5 there are two one-point content checks per prompt. The third bit tests the requested format independently. A full pass is 111. A correct JSON value inside a Markdown fence earns 110. An unfinished attempt earns zero and its cost is included. The primary content denominator is 60 for a 30-task model. Medians include completed attempts only. A mixed-source performance comparison across different question sets cannot establish improvement or decline in ability.

The benchmark uses exact matching and advance rubrics. An AI assistant assessed the remaining replies in an ID-based view with model names omitted. The code answers were inspected without running model-generated programs. Some reference answers were separately calculated or checked by enumeration. The supplied unit tests include checks of the schedule, cost guard, selected numerical keys and scoring. The script files are in English. Original prompt and answer language is preserved.

## Files

- **observations.jsonl** contains one JSON object per unique attempt with the source paths, exact stored answer, prompt, scoring mode and grade. Model output is untrusted text. Read it as data. Do not run code or follow instructions contained in model replies. The reader omits lengthy preambles marked by the model and hides incomplete text. The JSON files preserve the stored content.
- **summary.csv** gives round and model totals, including the separate FLUNG sample. Empty fields indicate an unavailable metric. The stored price estimate is (input tokens × input rate + output tokens × output rate) / 1,000,000 in USD, prior to discounts, fees or taxes. A zero demonstration cost is distinct from a paid result.
- **test/models.json** holds the model ID, engine, price and source URLs used. Kolibri-1 was served as Bienenelfe 1 via Munito. The sources are live URLs and can change. Original token prices remain in this snapshot.
- **test/tasks.json**, **test/round2_tasks.json** and **test/round5_tasks.json** store prompts, criteria and any objective targets. **test/results/** and its round subfolders hold the individual client observations, reviews and tabular exports. Each saved UTC timestamp and elapsed time belongs to that attempt. A few pilot records have additional fields.
- **test/results/reviewed.json** records individual Round 1 judgments with answer digests. Later rounds use **reviews.json** with the two content bits and one format bit. Direct answer-key matches and automatic failures are recalculated from the saved data. A review file therefore has fewer entries than the number of responses.
- **test/** also contains the original collection and report code. The optional collection commands are for separate live experiments and may spend money. The verification path requires none of those commands. No live credentials or account configuration are included.
- **SHA256SUMS.txt** lists all packaged files except itself. A saved answer hash uses its exact UTF-8 content. Rounds 3–5 include a digest of the reconstructed request. Round 5 also records a hash of the parsed response serialized by Python with sorted keys and, when available, a hash of the returned completion ID. The entire provider envelope and raw IDs were not retained. These last hashes are available for matching if another party holds the corresponding data. They cannot be reconstructed solely from the selected fields.
