"""
OpenEnv-style Customer Support Simulation System
(Rule-Based, No External APIs, Deterministic)
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple, Optional
import re

# === Models ===

@dataclass
class Observation:
    user_message: str
    turn_count: int
    is_done: bool
    context: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Action:
    response_text: str
    system_action: str = "NONE"

@dataclass
class Task:
    id: str
    difficulty: str
    description: str
    # Sequential user reactions based on progression state
    user_turns: Dict[int, str] 
    # Conditions required (system_action or string keywords) for agent to advance user's state
    transition_conditions: Dict[int, List[str]]
    expected_actions: List[str]
    max_turns: int = 10

# === Predefined Tasks ===

TASKS = {
    "easy": Task(
        id="T01",
        difficulty="Easy",
        description="Customer wants to check the status of order #12345.",
        user_turns={
            0: "Where is my order #12345?",
            1: "Okay, when will it arrive?",
            2: "Thank you, that's all."
        },
        transition_conditions={
            0: ["CHECK_ORDER"],
            1: ["tomorrow", "arrive", "on its way"]
        },
        expected_actions=["CHECK_ORDER"]
    ),
    "medium": Task(
        id="T02",
        difficulty="Medium",
        description="Customer complains about receiving a damaged product.",
        user_turns={
            0: "My item arrived completely smashed and broken.",
            1: "Here is the photo of the damage: [photo_link]",
            2: "Thanks for the refund."
        },
        transition_conditions={
            0: ["REQUEST_PHOTO", "photo", "evidence", "sorry"],
            1: ["ISSUE_REFUND"]
        },
        expected_actions=["REQUEST_PHOTO", "ISSUE_REFUND"]
    ),
    "hard": Task(
        id="T03",
        difficulty="Hard",
        description="Customer received wrong item, must return it for a refund.",
        user_turns={
            0: "I received a toaster but I ordered a laptop! order #999.",
            1: "Okay, I will return it. Please send instructions.",
            2: "I have shipped it back.",
            3: "Thanks for the refund."
        },
        transition_conditions={
            0: ["CHECK_ORDER"],
            1: ["REQUIRE_RETURN", "instructions", "send", "return"],
            2: ["ISSUE_REFUND"]
        },
        expected_actions=["CHECK_ORDER", "REQUIRE_RETURN", "ISSUE_REFUND"]
    )
}

# === Environment ===

class CustomerSupportEnv:
    def __init__(self, task: Task):
        self.task = task
        self.reset()
        
    def reset(self) -> Observation:
        self.turn_count = 0
        self.customer_state = 0
        self.is_done = False
        self.history: List[Tuple[Observation, Action, float]] = []
        self._completed_expected_actions = set()
        
        return self._get_obs()

    def _get_obs(self) -> Observation:
        msg = self.task.user_turns.get(self.customer_state, "I have nothing more to say.")
        return Observation(
            user_message=msg,
            turn_count=self.turn_count,
            is_done=self.is_done,
            context={"task_id": self.task.id, "customer_state": self.customer_state}
        )

    def step(self, action: Action) -> Tuple[Observation, float, bool, Dict[str, Any]]:
        self.turn_count += 1
        reward = 0.0
        
        # Check if max turns exceeded
        if self.turn_count >= self.task.max_turns:
            self.is_done = True
            reward -= 1.0  # Terminal penalty
            return self._get_obs(), reward, self.is_done, {"status": "timeout"}

        # Track completed actions
        if action.system_action in self.task.expected_actions:
            self._completed_expected_actions.add(action.system_action)

        # Check state transition (Did agent satisfy condition?)
        advanced = False
        if self.customer_state in self.task.transition_conditions:
            conditions = self.task.transition_conditions[self.customer_state]
            
            action_satisfied = action.system_action in conditions
            keyword_satisfied = any(req_kw.lower() in action.response_text.lower() for req_kw in conditions)
            
            if action_satisfied or keyword_satisfied:
                self.customer_state += 1
                reward += 0.5  # Progress reward
                advanced = True
                
        if not advanced:
            reward -= 0.2  # Penalty for non-progress (wasting a turn)
            # Detect loop (same action, no progress)
            if len(self.history) > 0 and self.history[-1][1] == action:
                reward -= 0.3 # Stronger penalty

        # Check for completion
        if self.customer_state >= max(self.task.user_turns.keys()):
            self.is_done = True
            reward += 1.0  # Terminal success reward
            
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
                "expected_actions_count": len(self.task.expected_actions)
            }
        }

# === Rule-Based Agent ===

class RuleBasedAgent:
    """A purely deterministic bot based on hardcoded keywords and heuristics."""
    
    def __init__(self):
        pass

    def act(self, obs: Observation) -> Action:
        msg = obs.user_message.lower()
        
        if "order #" in msg or "status" in msg or "received a" in msg:
            if "wrong" in msg or "ordered a" in msg:
                # Need to check order first 
                return Action(response_text="Let me check your order details.", system_action="CHECK_ORDER")
            else:
                return Action(response_text="Let me check the status of that order.", system_action="CHECK_ORDER")
                
        if "smashed" in msg or "broken" in msg or "damaged" in msg:
            return Action(response_text="I'm sorry to hear that. Please provide a photo of the damage.", system_action="REQUEST_PHOTO")
            
        if "[photo_link]" in msg:
            return Action(response_text="Thank you. I have issued a refund.", system_action="ISSUE_REFUND")
            
        if "when will it arrive" in msg:
            return Action(response_text="It is on its way and will arrive tomorrow.", system_action="NONE")
            
        if "okay, i will return it" in msg or "instructions" in msg:
            return Action(response_text="Please return the item. Here are instructions.", system_action="REQUIRE_RETURN")
            
        if "shipped it back" in msg:
            return Action(response_text="We got it. Issuing your refund now.", system_action="ISSUE_REFUND")

        # Fallback
        return Action(response_text="I am sorry, I do not understand. Could you rephrase?", system_action="NONE")

# === Grader ===

class DeterministicGrader:
    """Evaluates the final environment state strictly mathematically."""
    
    def __init__(self):
        pass
        
    def grade(self, env_state: Dict[str, Any]) -> float:
        history = env_state["history"]
        is_done = env_state["is_done"]
        turn_count = env_state["turn_count"]
        completed_actions = env_state["score_metrics"]["completed_actions"]
        expected_count = env_state["score_metrics"]["expected_actions_count"]
        
        # 1. Action Accuracy (50%)
        action_acc = len(completed_actions) / max(1, expected_count)
        
        # 2. Efficiency (30%)
        # Optimal turns usually roughly equals max_state, giving a bit of buffer
        efficiency_score = max(0.0, 1.0 - (turn_count * 0.05))
        
        # 3. Resolution (20%)
        resolution_score = 1.0 if is_done else 0.0
        
        final_score = (action_acc * 0.5) + (efficiency_score * 0.3) + (resolution_score * 0.2)
        return min(1.0, max(0.0, round(final_score, 2)))

# === Execution Workflow ===

def run_simulation():
    print("--- OpenEnv Customer Support System Initialized ---")
    grader = DeterministicGrader()
    agent = RuleBasedAgent()
    
    for level, task in TASKS.items():
        print(f"\n[Starting Task: {level.upper()}] - {task.description}")
        env = CustomerSupportEnv(task)
        obs = env.reset()
        
        print(f"Customer Turn 0: {obs.user_message}")
        
        total_reward = 0.0
        while not obs.is_done:
            action = agent.act(obs)
            print(f"Agent Action: {action.system_action} | Response: '{action.response_text}'")
            
            obs, reward, done, info = env.step(action)
            total_reward += reward
            
            if not done:
                print(f"Customer Turn {obs.turn_count}: {obs.user_message} (Step Reward: {reward})")
            else:
                print(f"Customer Terminated. (Final Reward: {reward})")
                
        final_state = env.state()
        score = grader.grade(final_state)
        print(f"--- Task {level.upper()} Complete ---")
        print(f"Total Cumulative Reward: {total_reward:.2f}")
        print(f"Final Grader Score (0.0 - 1.0): {score}")

if __name__ == "__main__":
    run_simulation()
