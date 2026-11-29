import pandas as pd
from offtrack.data import load_scenarios

df = pd.read_csv('results/results_v1_v2.csv')
expected = {s.id: s.expected for s in load_scenarios()}
df["expected_on_track"] = df["scenario"].map(lambda sid: expected[sid].on_track)
df["expected_issue"] = df["scenario"].map(lambda sid: expected[sid].issue)

df["on_track_correct"] = df["expected_on_track"] == df["predicted_on_track"]
df["issue_correct"] = df["expected_issue"] == df["predicted_issue"]

summary = df.groupby(["provider", "prompt"])[["on_track_correct", "issue_correct"]].mean()
print(summary)

print("\nWrong issue: ")
print(df[~df["issue_correct"]][["scenario", "provider", "expected_issue", "predicted_issue"]])
