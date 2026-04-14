"""
Evaluator stubs to record steps and allow human rating later.
For experiments, replace with a proper annotation UI or MTurk/Prolific pipeline.
"""

import json, os

class Evaluator:
    def __init__(self, output_dir="outputs"):
        self.steps = []
        self.output_dir = output_dir

    def ingest_step(self, step, agent, action, env):
        rec = {
            "step": step,
            "agent": agent.meta["id"],
            "action_type": action.get("action_type"),
            "text": action.get("text")
        }
        self.steps.append(rec)

    def finalise(self, env):
        fn = os.path.join(self.output_dir, "evaluation_steps.json")
        with open(fn, "w") as fh:
            json.dump(self.steps, fh, indent=2)
        # save votes & final artefacts for external rating
        with open(os.path.join(self.output_dir, "votes_and_artifacts.json"), "w") as fh:
            json.dump({
                "votes": env.votes,
                "artifacts": env.artifacts
            }, fh, indent=2)
