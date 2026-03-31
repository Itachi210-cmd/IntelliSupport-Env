from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple, Optional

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
    reasoning: str = ""

@dataclass
class Task:
    id: str
    difficulty: str
    description: str
    user_turns: Dict[int, str]
    frustration_turns: Dict[int, Tuple[str, ...]]
    transition_conditions: Dict[int, List[str]]
    expected_actions: List[str]
    max_turns: int = 10
    max_frustration: int = 3
