from typing import Dict, Any

class DeterministicGrader:
    def __init__(self):
        pass
        
    def grade(self, env_state: Dict[str, Any]) -> float:
        is_done = env_state["is_done"]
        turn_count = env_state["turn_count"]
        completed = env_state["score_metrics"]["completed_actions"]
        expected = env_state["score_metrics"]["expected_actions_count"]
        frustration = env_state["score_metrics"]["frustration"]
        
        # Action Accuracy
        acc = len(completed) / max(1, expected)
        
        # Efficiency
        eff = max(0.0, 1.0 - (turn_count * 0.05))
        
        # Frustration Penalty
        frust_pen = frustration * 0.1
        
        res = 1.0 if is_done and frustration == 0 else 0.5 if is_done else 0.0
        
        score = (acc * 0.4) + (eff * 0.3) + (res * 0.3) - frust_pen
        return min(1.0, max(0.0, round(score, 2)))
