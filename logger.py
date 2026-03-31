import json
import os
import time

class SimulationLogger:
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        self.session_id = str(int(time.time()))
        self.log_file = os.path.join(self.log_dir, f"session_{self.session_id}.json")
        self.data = []

    def log_step(self, task_id, turn, action, reward, state, outcome=None):
        entry = {
            "task_id": task_id,
            "turn": turn,
            "action": action.system_action if action else None,
            "response": action.response_text if action else None,
            "reward": reward,
            "customer_state": state,
            "outcome": outcome
        }
        self.data.append(entry)
        with open(self.log_file, "w") as f:
            json.dump(self.data, f, indent=4)
