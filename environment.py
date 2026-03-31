from typing import Tuple, Dict, Any, List
from models import Task, Observation, Action

class CustomerSupportEnv:
    def __init__(self, task: Task):
        self.task = task
        self.reset()
        
    def reset(self) -> Observation:
        self.turn_count = 0
        self.customer_state = 0
        self.frustration = 0
        self.is_done = False
        self.history: List[Tuple[Observation, Action, float]] = []
        self._completed_expected_actions = set()
        return self._get_obs()

    def _get_obs(self) -> Observation:
        if self.frustration > 0 and self.customer_state in self.task.frustration_turns:
            turns = self.task.frustration_turns[self.customer_state]
            idx = min(self.frustration - 1, len(turns) - 1)
            msg = turns[idx]
        else:
            msg = self.task.user_turns.get(self.customer_state, "I have nothing more to say.")
            
        recent_actions = [a.system_action for o, a, r in self.history[-3:]]
        
        return Observation(
            user_message=msg,
            turn_count=self.turn_count,
            is_done=self.is_done,
            context={
                "task_id": self.task.id, 
                "customer_state": self.customer_state,
                "frustration": self.frustration,
                "recent_actions": recent_actions
            }
        )

    def step(self, action: Action) -> Tuple[Observation, float, bool, Dict[str, Any]]:
        self.turn_count += 1
        reward = 0.0
        
        if self.turn_count >= self.task.max_turns:
            self.is_done = True
            return self._get_obs(), -1.0, self.is_done, {"status": "timeout"}

        if action.system_action in self.task.expected_actions:
            self._completed_expected_actions.add(action.system_action)

        advanced = False
        if self.customer_state in self.task.transition_conditions:
            conditions = self.task.transition_conditions[self.customer_state]
            action_satisfied = action.system_action in conditions
            keyword_satisfied = any(req_kw.lower() in action.response_text.lower() for req_kw in conditions)
            
            if action_satisfied or keyword_satisfied:
                self.customer_state += 1
                self.frustration = max(0, self.frustration - 1)
                reward += 0.5
                advanced = True
                
        if not advanced:
            self.frustration += 1
            reward -= 0.3 # Wrong action penalty
            
            # Loop detection
            if len(self.history) > 0 and self.history[-1][1].system_action == action.system_action:
                reward -= 0.5 # Repeated action penalty
                
            if self.frustration >= self.task.max_frustration:
                self.is_done = True
                return self._get_obs(), -1.0, self.is_done, {"status": "customer_left_angry"}

        if self.customer_state >= max(self.task.user_turns.keys()):
            self.is_done = True
            reward += 1.0 # Success
            # Efficient resolution bonus
            optimal_turns = len(self.task.user_turns)
            if self.turn_count <= optimal_turns + 1:
                reward += 0.5
            
        obs = self._get_obs()
        self.history.append((obs, action, reward))
        return obs, reward, self.is_done, {"status": "resolved" if self.is_done else "ongoing"}

    def state(self) -> Dict[str, Any]:
        return {
            "task": self.task.id,
            "turn_count": self.turn_count,
            "is_done": self.is_done,
            "history": self.history,
            "score_metrics": {
                "completed_actions": list(self._completed_expected_actions),
                "expected_actions_count": len(self.task.expected_actions),
                "frustration": self.frustration
            }
        }
