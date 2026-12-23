"""Turn raw LLM text into a validated Decision, or raise DecisionError (Chapter 7)."""
import json
import re
from agents.base_agent import Decision
from ai.prompts import ROLE_ACTIONS
from communication.message_system import (Message, VALID_KINDS, VALID_PRIORITIES)
from simulation.actions import Action
AGENT_NAMES = {"Leader", "Farmer", "Miner", "Builder", "Economist", "ALL"}
MAX_MESSAGES = 3
MAX_CONTENT_CHARS = 200
BUILDING_TYPES = {"farm", "house", "storage"}
class DecisionError(Exception):
    """The model's reply was unusable. The caller should fall back to rules."""
def extract_json(text: str) -> dict:
    """Models sometimes wrap JSON in ```json fences or add chatter. Be tolerant."""
    text = text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fenced:
        text = fenced.group(1)
    else:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end == -1:
            raise DecisionError("no JSON object found")
        text = text[start:end + 1]
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DecisionError(f"invalid JSON: {exc}")
    if not isinstance(data, dict):
        raise DecisionError("JSON root must be an object")
    return data
def parse_decision(text: str, role: str, sender: str) -> Decision:
    data = extract_json(text)
    
    action_name = data.get("action")
    if action_name not in ROLE_ACTIONS[role]:
        raise DecisionError(f"action {action_name!r} not allowed for {role}")
    params = data.get("params", {})
    if not isinstance(params, dict):
        raise DecisionError("params must be an object")
    if action_name == "start_build" and params.get("type") not in BUILDING_TYPES:
        raise DecisionError("start_build needs params.type = farm|house|storage")
    
    messages = []
    raw_msgs = data.get("messages", [])
    if not isinstance(raw_msgs, list):
        raise DecisionError("messages must be a list")
    for raw in raw_msgs[:MAX_MESSAGES]:
        if not isinstance(raw, dict):
            raise DecisionError("each message must be an object")
        receiver = raw.get("receiver")
        kind = raw.get("kind", "info")
        priority = raw.get("priority", "normal")
        content = str(raw.get("content", ""))[:MAX_CONTENT_CHARS]
        if receiver not in AGENT_NAMES or receiver == sender:
            raise DecisionError(f"bad receiver {receiver!r}")
        if kind not in VALID_KINDS or priority not in VALID_PRIORITIES:
            raise DecisionError("bad message kind or priority")
        messages.append(Message(sender, receiver, kind, content, priority))
    return Decision(Action(action_name, params), messages,
                    str(data.get("reasoning", ""))[:200])