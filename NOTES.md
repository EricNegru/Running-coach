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
- Hypothesis for v2: In v2 I will specifically mention how runs planned for later in the week should be treated, because so far they counted as missing.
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