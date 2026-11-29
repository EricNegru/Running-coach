
import pandas as pd

from offtrack.data import load_scenarios

df = pd.read_csv("results/results_v1_v2.csv")
df = df[df["prompt"] == "v2"]

why = {s.id: s.expected.why for s in load_scenarios()}
df["expected_why"] = df["scenario"].map(why)

sheet = df[["scenario", "provider", "expected_why", "advice"]].copy()
for col in ["specific", "safe", "doable"]:
    sheet[col] = ""

sheet.to_csv("results/advice_scores.csv", index=False, encoding="utf-8-sig")
print(f"Saved {len(sheet)} rows to results/advice_scores.csv")