import pandas as pd

df = pd.read_csv('results/results_v1.csv')

df["on_track_correct"] = df["expected_on_track"] == df["predicted_on_track"]
df["issue_correct"] = df["expected_issue"] == df["predicted_issue"]

summary = df.groupby("provider")[["on_track_correct", "issue_correct"]].mean()
print(summary)

print("\nWrong issue: ")
print(df[~df["issue_correct"]][["scenario", "provider", "expected_issue", "predicted_issue"]])
