"""BaseAgent: the shared skeleton every CIV-5 agent inherits (Chapter 5)."""
from dataclasses import dataclass, field
from typing import List
from communication.message_system import Message
from simulation.actions import Action
@dataclass
class Decision:
    """What an agent hands back to the engine each turn.
    The agent only PROPOSES. The engine validates and executes.
    """
    action: Action
    messages: List[Message] = field(default_factory=list)
    reasoning: str = ""          # short explanation, useful for logs and LLMs
class BaseAgent:
    role = "Agent"
    MEMORY_LIMIT = 20            # short-term memory length
    def __init__(self, name: str = None):
        self.name = name or self.role
        self.memory = []         # short-term memory: recent strings
        self.directive = None    # most recent order from the Leader
    # ---- called by the engine ------------------------------------------
    def decide(self, obs: dict, inbox: List[Message]) -> Decision:
        """Look at the world + messages, return a Decision. Subclasses override."""
        raise NotImplementedError("Each agent must implement decide()")
    def remember(self, day: int, action: Action, result) -> None:
        status = "OK" if result.ok else "FAILED"
        self.memory.append(f"Day {day}: {action.name} -> {status} ({result.summary})")
        self.memory = self.memory[-self.MEMORY_LIMIT:]
    # ---- helpers for subclasses ----------------------------------------
    def read_directives(self, inbox: List[Message]) -> None:
        for msg in inbox:
            if msg.kind == "directive":
                self.directive = msg.content
    def say(self, receiver: str, kind: str, content: str,
            priority: str = "normal", data: dict = None) -> Message:
        return Message(self.name, receiver, kind, content, priority, data=data or {})