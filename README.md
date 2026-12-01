# Off-track coach

![tests](https://github.com/EricNegru/Running-coach/actions/workflows/tests.yml/badge.svg)

An LLM that reads a runner's training plan and recent runs, decides whether they are off track, and suggests what to do next, plus an evaluation of how accurate and how safe that advice is across two models and two prompt versions.

## The problem


Deciding whether a runner is off track is harder than it sounds. Many things are easy to misread, for example: if it's Friday and a run is scheduled for Sunday, it hasn't been missed, it just hasn't happened yet. Mild tightness that eases during a run needs different advice from knee pain that stops a person from running. LLMs can give wrong answers while sounding confident, which is a serious problem in a coaching product as telling a runner to push through pain can cause injury. This project measures how accurately two models detect when a runner is off track, and how specific, safe, correct and doable their advice is.

## Results

### Issue accuracy (12 scenarios, single run each)

| Model | v1, label first | v1, reason first | v2, reason first + rules |
|---|---|---|---|
| gpt-oss-20b (via Groq) | 33% | 50% | **83%** |
| gemini-3.5-flash-lite | 75% | 67% | **83%** |

- **v1 → v2 took gpt-oss-20b from 33% to 83%.** Two changes: asking the model to write its reasoning *before* choosing a label, then adding explicit rules and category definitions to the prompt.
- **Gemini's changes are within noise.** Each step moved it by one or two scenarios, in different directions, and repeated runs with nothing changed gave different answers.

### Advice quality (v2, scored by hand 1-3)

| Model | Specific | Safe | Doable | Correct |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 2.17 | 2.92 | 3.00 | 2.42 |
| gpt-oss-20b | 2.17 | 2.83 | 2.83 | 2.25 |

Scores: 3 = good (uses the runner's data / safe / clear next step / addresses the real issue with correct facts), 2 = partly, 1 = poor

"Correct" (does the advice address the real issue, with the facts right?) was added after the first three criteria failed to catch confident but wrong advice, e.g. *"Keep up the great work"* to a runner whose race goal was at risk.

## Key findings

1. **Both models counted runs planned for later in the week as missed.** On a Friday, an unrun Sunday long run was treated as missed. This was the most common v1 error. A rule that only runs planned up to today can be missed fixed the scenario built to test it, although gpt-oss-20b still made this error in two other scenarios (s04, s06).
2. **Reasoning before labelling helped the smaller model, but didn't fully fix it.** In v1, gpt-oss-20b sometimes identified the real problem in its reasoning, then labelled it as no problem, because the label was generated first. Putting the reasoning first moved it from 33% to 50%, only two scenarios, so this alone could be noise, and two answers still contradicted their own reasoning (s03, s08). With the v2 rules and category definitions, that stopped happening, and accuracy reached 83%.
3. **v1 gave unsafe advice.** For worsening knee pain that stopped a run, gpt-oss-20b suggested a short run the next day. v2 added explicit safety rules: stop and see a professional for pain that persists, worsens or stops a run, and never make up missed runs.
4. **Advice can sound specific, safe and doable while being wrong.** My first rubric missed this entirely. Adding a correctness criterion showed 6 of 24 answers getting the facts wrong (e.g. "rest on Sunday" when Sunday is the long run).
5. **Some errors are better fixed in code than in the prompt.** Gemini never noticed tempo runs that were 35 s/km too slow. gpt-oss-20b noticed them in its reasoning but chose a different label, because it also counted a future run as missed. Pace differences are simple arithmetic and should be computed in code, not left to the model.

Full analysis, with examples for every finding: [NOTES.md](NOTES.md).

## How it works

1. **Scenarios** `data/scenarios/scenarios.json`: 12 hand-written cases on a 6-week beginner 10k plan, each with recent runs and an expected answer: on track or not, the issue category, and a coach's reasoning. Covers missed runs, pace too fast or too slow, distance jumps, pain, borderline cases and on-track cases.
2. **Prompt** `offtrack/prompts.py`: the plan, completed runs and today's date. v2 adds rules and category definitions based on the v1 errors.
3. **Models** `offtrack/llm.py`: Gemini and gpt-oss-20b (via Groq). Both return structured JSON validated with Pydantic (`reason`, `on_track`, `issue`, `advice`).
4. **Evaluation**: `evaluate.py` runs every scenario × prompt × model and saves the answers. `summarise.py` scores them against the current answer key. The advice is then scored by hand.
5. **Tests and CI**: pytest checks the data helpers, the scenario file and label consistency, and runs on every push with GitHub Actions. No API calls are made in tests.

## Limitations

- 12 scenarios and one training plan, so one scenario is 8.3 percentage points.
- A single run per configuration. Repeated runs showed some answers change with nothing changed, so small differences are noise.
- The answer key and the advice scores are my own judgement, from one rater.
- One scenario (s12, runs moved to different days) was relabelled after seeing the v2 results, because the original label conflicted with my own rule. Excluding it, gpt-oss-20b still improves from 45% to 82%.
- One v2 answer (s07, gpt-oss-20b) failed JSON validation and is counted as wrong, so the 83% is, if anything, slightly too low.

## What I'd do next

- Compute the difference between each run's pace and its target in code, and give it to the model, because Gemini never noticed the slow tempo runs in s04, and gpt-oss-20b noticed but was distracted by a future run.

- Try a larger model such as gpt-oss-120b, to see whether gpt-oss-20b's misreading of the data in v1 was a size limitation.

- Repeat the runs several times so I have a bigger pool of data from which to understand if and how much the prompt changes affected the accuracy.

- Use an LLM as a judge for advice scoring because hand scoring is not feasible beyond a few dozen answers. Comparing it with my own scores would show whether it can be trusted.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then add your Gemini and Groq API keys

python evaluate.py               # run all scenarios × prompts × models (~48 API calls)
python summarise.py              # accuracy per model and prompt
pytest                           # tests (no API calls)
```

## Layout

```
data/plans/              training plan (JSON)
data/scenarios/          12 test scenarios with expected answers
offtrack/schemas.py      Pydantic models for plans, runs, scenarios and the model's answer
offtrack/data.py         loading, plus pace and distance helpers
offtrack/prompts.py      prompt v1 and v2
offtrack/llm.py          Gemini and Groq clients returning a validated answer
evaluate.py              runs the evaluation and saves results/results_v1_v2.csv
summarise.py             accuracy tables from saved results
make_scoring_sheet.py    builds the sheet for hand-scoring advice
results/                 model answers and advice scores
tests/                   pytest tests
NOTES.md                 findings and design decisions
```