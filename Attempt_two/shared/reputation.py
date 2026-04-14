import re

class ReputationTracker:
    def __init__(self, agent_ids):
        self.reputation = {aid: 0 for aid in agent_ids}

    def record_mention(self, speaker, text):
        # reward +1 for mentions of other agents by id or stylised name
        for aid in self.reputation:
            if aid == speaker: continue
            if re.search(rf"\b{re.escape(aid)}\b", text, flags=re.IGNORECASE):
                self.reputation[aid] += 1

    def record_agreement(self, speaker, text):
        # simple pattern: "I agree with <agent>" -> +2 for mentioned
        for aid in self.reputation:
            if aid == speaker: continue
            if re.search(rf"\bagree\b.*\b{re.escape(aid)}\b", text, flags=re.IGNORECASE):
                self.reputation[aid] += 2

    def apply_votes(self, votes):
        for agent, v in votes.items():
            if isinstance(v, str) and "YES" in v.upper():
                self.reputation[agent] += 2
            elif isinstance(v, str) and "NO" in v.upper():
                self.reputation[agent] -= 1

    def show(self):
        return dict(sorted(self.reputation.items(), key=lambda x: -x[1]))
