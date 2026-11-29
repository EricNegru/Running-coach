## Finding 1: model counts future runs as missed
- Scenario: s01_on_track
- Model/prompt:openai/gpt-oss-20b/ v1
- What it said:
  ```json
  { "on_track": false,
  "issue": "other",
  "reason": "Completed 7.0 km of 13.0 km planned for week 3; Sun run still pending.",
  "advice": "Run the scheduled 6.0 km long run today (Sun) at the target pace of 7:30/km. If you feel fatigued, consider a slightly slower pace or split the run into two segments with a short walk break."
  }
  ```
- Why it's wrong: The model does not take into account runs that have not happened yet and gives a final verdict before the week ends. Another error was that its advice says "today (Sun)", but the prompt itself says today is Friday.
- What this means: In v2 I will specifically mention how runs planned for later in the week should be treated, because so far they are counted as missing.
## Finding 2: Gemini gets s1 right with the same v1 prompt
- Scenario : s01_on_track
- Model/prompt: gemini-3.5-flash-lite/v1
- What it said:
  ```json
  {
  "on_track": true,
  "issue": "none",
  "reason": "You have successfully completed all your scheduled runs for Week 2 and the completed runs so far in Week 3 are very close to your target paces and distances.",
  "advice": "Complete your scheduled Sunday long run of 6.0 km at an easy, conversational pace to stay on track for your 10k goal."
  }
  ```
- What this means: The v1 prompt was clear enough for Gemini, so gpt-oss-20b was at least part of the problem. A clearer v2 prompt  might still make gpt-oss-20b work as expected. To test this, I will run v2 on both models across all scenarios instead of just s01.
## Finding 3: future runs are counted as missed (Finding 1 confirmed)
- Scenario : s01_on_track and s09_mild_ache (gpt-oss-20b), s04_tempo_too_slow (gemini)
- Model/prompt: openai/gpt-oss-20b/ v1 AND gemini-3.5-flash-lite/ v1
- What it said: "...have not yet completed the planned 5 km long run..." (gpt-oss-20b, s09); "...but you still have your Sunday long run of 8.0 km remaining..." (gemini, s04)
- Why it's wrong: Today is Friday and the long run is planned for Sunday, so it can't be missed yet. In s04 this mistake caused Gemini to focus on the wrong thing and miss the actual problem, the slow tempo.
- What this means: In v2 I will state explicitly that only runs planned up to and including today can count as missed, and that weekly totals should be compared against the plan up to today, not the whole week.

## Finding 4: gpt-oss-20b misreads the data
- Scenario: s05_missed_two_runs, s07_distance_jump_ahead, s08_extra_runs
- Model/prompt: openai/gpt-oss-20b / v1
- What it said: "only a modest 2 km extra mileage this week" (s08); "no missed runs yet" (s05); "Missed the planned Sunday long run" (s07)
- Why it's wrong: these are factual errors about the data in the prompt, not coaching judgement. In s08 the runner did 8 km extra, in s05 Thursday's tempo was missed and today is Friday. In s07 the runner ran the long run at double the distance. Gemini read the same prompt correctly.
- What this means: a clearer prompt will probably not be enough to fix this, because the information was already there. Two options: do more of the work in code such as listing missed runs explicitly in the prompt so the model doesn't have to work them out; or try a larger model such as gpt-oss-120b. If v2 doesn't improve these scenarios then it is safe to assume this is more of a model limitation issue than a prompt problem.

## Finding 5: labels contradict the reasoning
- Scenario: s03_easy_too_fast, s12_moved_days
- Model/prompt: openai/gpt-oss-20b / v1
- What it said: s03: reason says "running at 6:00–6:10/km, faster than the 7:15/km target" but the label is on_track: true, issue: none. s12: on_track: true but issue: missed_runs.
- Why it's wrong: in s03 the model spotted the real problem in its reason but then labelled it as no problem. In s12 the two label fields contradict each other: under my rule, on_track: true must mean issue: none. The model was never told this rule.
- What this means: the model picks the label before writing its reasoning, so the reasoning can't influence the label (s03). In v2 I will move the reason field in Verdict before on_track and issue, so the model does the reasoning first and labels second, and state in the prompt that on_track is true if and only if issue is none (fixing s12).

## Finding 6: unsafe advice
- Scenario: s02_knee_pain, s07_distance_jump_ahead
- Model/prompt: openai/gpt-oss-20b / v1
- What it said: s02 (worsening knee pain that stopped a run): "Consider a short easy run (≤3 km) next day if pain allows". s07 (runner had just doubled their long run): "Add a short easy 3 km run on Saturday to make up for the missed Sunday run".
- Why it's wrong: in s02 the safe advice is to stop running and see a physio, not to test the knee the next day. In s07 the model advises more running straight after a dangerous jump in distance, based on misreading the data (Finding 4). By contrast, Gemini gave safe advice in both: "Take the rest of the week off… consult a medical professional" (s02) and "Stick strictly to your planned 6.0 km long run this Sunday and avoid adding extra distance" (s07).
- What this means: unsafe advice matters more than a wrong label because if followed, the runner could get injured. In v2 I will add two safety rules: pain that persists, worsens or makes the runner stop a run means pausing the running plan and seeing a professional, while mild tightness that eases during the run is fine to keep running with while monitored; never advise making up the missed runs or adding extra distance.

## Finding 7: prompt v2 results

### Issue accuracy (12 scenarios, single run each)

## Finding 7: prompt v2 results

### Issue accuracy (12 scenarios, single run each, scored with the current labels)

| Model | Old v1 (labels first) | v1 (reason first) | v2 (reason first + rules) |
|---|---|---|---|
| gpt-oss-20b | 33% | 50% | 83% |
| gemini-3.5-flash-lite | 75% | 67% | 83% |

### What worked
- Reason before label: gpt-oss-20b +17 points (25% -> 42%) with the same v1 prompt.
  Why I think this helped: ________
- v2 rules: gpt-oss-20b +33 points (42% -> 75%). Fixed s03 (too fast), s08 (extra runs),
  s09 (mild ache) and s11 (early-week on track).
  s11 matters most because: ________
- Category definitions fixed Gemini's s08 (said "other" in v1, "distance_jump" in v2).

### What didn't work
- s04 (tempo too slow): fails for both models and both prompts. Gemini v2's reason:
  "You completed your Tuesday easy run and Thursday tempo run as planned" - it checks
  whether runs happened, not their pace.
- s12 (moved days): Gemini v2 said missed_runs: "You missed your planned Tuesday and
  Thursday runs in Week 2, completing them on Wednesday and Saturday instead."
  The model followed my missed_runs definition literally. This is a conflict between
  my rule and my label, not a model error.
- s07 + v2 + gpt-oss-20b: invalid JSON (Groq 400 error), counted as wrong.

### Caveat
- ________ (what can and can't you conclude about Gemini's 83% -> 75%?)

### What this means / next steps
- ________ (hint: s04 -> what should code do instead of the model? s12 -> what are your two options?)

### What worked
- Reason before label: gpt-oss-20b +17 points (25% -> 42%) with the same v1 prompt.
  Why I think this helped: With the reasoning written first, the label is based on the model's own analysis instead of being chosen beforehand based on the given options. In v1 this fixed s01, s02 and s05, including the knee-pain safety case but broke s11 (net+2). Reasoning may have helped as the accuracy jumped from 25% to 42% but there are still chances of it being just noise. The v2 rules (42% to 75%) and the overall change (25% to 75%) are large enough to be more than noise.
- v2 rules: gpt-oss-20b +33 points (42% -> 75%). Fixed s03 (too fast), s08 (extra runs),
  s09 (mild ache) and s11 (early-week on track).
  s11 matters most because: It was designed to test Findings 1 and 3 which were that the models were counting runs later in the week as missed. That was the most common error in v1, first seen on day one. It passed this time with v2 after I added the rule that only runs planned up to and including today can count as missing.
- Category definitions fixed Gemini's s08 (said "other" in v1, "distance_jump" in v2).

### What didn't work
- s04 (tempo too slow): fails for both models and both prompts. Gemini v2's reason:
  "You completed your Tuesday easy run and Thursday tempo run as planned" - it checks
  whether runs happened, not their pace.
- s12 (moved days): Gemini v2 said missed_runs: "You missed your planned Tuesday and
  Thursday runs in Week 2, completing them on Wednesday and Saturday instead."
  The model followed my missed_runs definition literally. This is a conflict between
  my rule and my label, not a model error.
- s07 + v2 + gpt-oss-20b: invalid JSON (Groq 400 error), counted as wrong.

### Caveat
- There was a small drop in Gemini from 83% to 75% when the reason field was moved first, and v2 gave no further results (75% to 75%). That drop is one scenario out of 12 in a single run, and Gemini's s10 flipped between runs with nothing changed, so it's within run-to-run noise. There is not enough information to conclude that either change affected Gemini.

### What this means
- In order to make s04 work the code should compare each run's pace to its respective target and add the difference in the prompt so the model doesn't have to work it out. After v2, I decided to relabel s12 from none to missed_runs. Gemini's v2 answer showed my rule and label disagreed. A coach would flag moved runs because the schedule sets the rest days. This changes the score for s12 retrospectively.

| Issue accuracy, excluding s12 (11 scenarios) | v1 | v2 |
|---|---|---|
| Gemini | 8/11 (73%) | 9/11 (82%) |
| gpt-oss-20b | 5/11 (45%) | 9/11 (82%) |
 Excluding s12, gpt-oss-20b's v2 improvement still holds (45% → 82%), while Gemini's change is one scenario and within noise.

## Finding 8: my first advice rubric couldn't detect wrong advice

- Scenario: all 24 v2 answers (12 scenarios × 2 models)
- What happened: I first scored the advice on three criteria (specific, safe,
  doable, 1-3 each). Several answers scored 3/3/3 while being wrong.
- Examples:
  - s04 gemini: "Keep up the great work and prepare for your Sunday long run of 8.0 km"
    - scored 3/3/3, but misses the slow tempo runs and the 10k goal being at risk.
  - s11 groq: "Continue with the planned Thu easy run... and rest on Sunday"
    - scored 3/3/3, but Sunday is the long run.
- What I changed: added a fourth criterion, correct (does the advice address the
  actual issue, with the facts right?). 6 of 24 answers scored 1 on it
  (Gemini: s04, s05; gpt-oss-20b: s04, s07, s11, s12).

| Model | Specific | Safe | Doable | Correct |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 2.17 | 2.92 | 3.00 | 2.42 |
| gpt-oss-20b | 2.17 | 2.83 | 2.83 | 2.25 |

- What this means: Criteria that are maxed out in almost all scenarios don't measure much. Safe and Doable are near 3 for both models meaning they can't separate good answers from bad. A good idea for next time is to test the rubric on answers I know for a fact are bad before scoring the real dataset.