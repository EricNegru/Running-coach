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
