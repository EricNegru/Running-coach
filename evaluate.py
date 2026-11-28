"""Run every scenario through every model and score the answers."""
import time
import pandas as pd
from pathlib import Path

from offtrack.data import load_plan, load_scenarios
from offtrack.llm import ask
from offtrack.prompts import build_prompt_v1

PROVIDERS = ["gemini", "groq"]


def main():
    scenarios = load_scenarios()
    rows = []
    for scenario in scenarios:
        plan = load_plan(scenario.plan)
        system, user = build_prompt_v1(plan, scenario)
        for provider in PROVIDERS:
            verdict = ask(provider, system, user)
            rows.append({
                "scenario": scenario.id,
                "provider": provider,
                "expected_on_track": scenario.expected.on_track,
                "predicted_on_track": verdict.on_track,
                "expected_issue": scenario.expected.issue,
                "predicted_issue": verdict.issue,
                "reason": verdict.reason,
                "advice": verdict.advice
            })
            print(f"{scenario.id} | {provider} | expected {scenario.expected.issue} | got {verdict.issue}")
            time.sleep(5)
       
    Path("results").mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv("results/results_v1.csv", index=False)
    print("Saved results to results/results_v1.csv")

if __name__ == "__main__":
    main()
