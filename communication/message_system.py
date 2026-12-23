from dataclasses import dataclass, field
from typing import Dict, List
VALID_KINDS = {"report", "request", "directive", "info", "ack"}
VALID_PRIORITIES = {"low", "normal", "high"}
@dataclass
class Message:
    sender: str
    receiver: str          # an agent name, or "ALL" for broadcast
    kind: str              # one of VALID_KINDS
    content: str
    priority: str = "normal"
    day: int = 0
    data: dict = field(default_factory=dict)
    def __post_init__(self):
        if self.kind not in VALID_KINDS:
            raise ValueError(f"Unknown message kind: {self.kind}")
        if self.priority not in VALID_PRIORITIES:
            raise ValueError(f"Unknown priority: {self.priority}")
class MessageBus:
    """Stores undelivered messages per agent plus a permanent history."""
    def __init__(self, agent_names: List[str], enabled: bool = True):
        self.enabled = enabled
        self.day = 0
        self._inboxes: Dict[str, List[Message]] = {n: [] for n in agent_names}
        self.history: List[Message] = []
    def send(self, msg: Message) -> None:
        if not self.enabled:
                   return                      # Experiment D: communication switched off
        msg.day = self.day
        self.history.append(msg)
        targets = list(self._inboxes) if msg.receiver == "ALL" else [msg.receiver]
        for name in targets:
            if name in self._inboxes and name != msg.sender:
                self._inboxes[name].append(msg)
    def pop_inbox(self, name: str) -> List[Message]:
        """Return and clear an agent's unread messages (high priority first)."""
        order = {"high": 0, "normal": 1, "low": 2}
        msgs = sorted(self._inboxes.get(name, []), key=lambda m: order[m.priority])
        self._inboxes[name] = []
        return msgs
