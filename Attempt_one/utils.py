"""
TimestampLogger: logs messages & artifacts.
"""

import os, json, time
from datetime import datetime

class TimestampLogger:
    def __init__(self, output_dir="outputs"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.messages = []

    def log_message(self, msg):
        ts = datetime.utcnow().isoformat() + "Z"
        rec = {"timestamp": ts, **msg}
        self.messages.append(rec)
        # append to file for streaming
        with open(os.path.join(self.output_dir, "transcript.json"), "w") as fh:
            json.dump(self.messages, fh, indent=2)

    def save_artifacts(self, artifacts):
        with open(os.path.join(self.output_dir, "artifacts.json"), "w") as fh:
            json.dump(artifacts, fh, indent=2)

def seed_all(seed):
    import random, numpy as np
    random.seed(seed)
    np.random.seed(seed)
