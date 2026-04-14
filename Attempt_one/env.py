"""
CommitteeEnvironment: shared message bus and artifacts.
"""

import json
from collections import deque

class CommitteeEnvironment:
    def __init__(self, agents, attachments=""):
        self.agents = {a.id: a for a in agents}
        self.messages = []  # chronological
        self.attachments = attachments
        self.artifacts = {}
        self.votes = {}
        self.terminated = False

    def post_message(self, msg):
        # msg: {sender, text}
        self.messages.append(msg)

    def get_context_for(self, agent):
        return {
            "agent_id": agent.id,
            "recent_messages": self.messages[-16:],
            "attachments": self.attachments,
            "artifacts": self.artifacts
        }

    def apply_action(self, agent, action):
        # action: {"text","action_type"}
        self.post_message({"sender": agent.id, "text": action.get("text") or ""})
        if action.get("action_type") == "propose_document":
            # append to artifacts
            self.artifacts.setdefault("proposals", []).append({
                "by": agent.id,
                "text": action["text"]
            })
        # Simple rule: if proposals >=3 and last proposal includes 'final' -> vote
        if len(self.artifacts.get("proposals", [])) >= 3 and "final" in action.get("text", "").lower():
            self._run_vote()

    def _run_vote(self):
        # naive majority vote: ask all agents to vote yes/no based on their last message
        for aid, a in self.agents.items():
            # heuristics for demo: if last message by this agent contains 'support' -> yes
            last = next((m for m in reversed(self.messages) if m["sender"] == aid), None)
            vote = "abstain"
            if last and ("support" in last["text"].lower() or "agree" in last["text"].lower()):
                vote = "yes"
            elif last and ("concern" in last["text"].lower() or "oppose" in last["text"].lower()):
                vote = "no"
            else:
                vote = "yes"  # default for demo
            self.votes[aid] = vote
        # decide
        yes = sum(1 for v in self.votes.values() if v == "yes")
        no = sum(1 for v in self.votes.values() if v == "no")
        if yes >= no:
            self.artifacts["final_policy"] = self.artifacts["proposals"][-1]["text"]
        self.terminated = True

    def check_termination(self):
        return self.terminated

    def collect_artifacts(self):
        return self.artifacts
