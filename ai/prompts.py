import json

ROLE_ACTIONS = {
    "Farmer":    ["farm_food", "rest"],
    "Miner":     ["mine_stone", "chop_wood", "rest"],
    "Builder":   ["start_build", "work_build", "rest"],
    "Economist": ["audit"],
    "Leader":    ["review"],
}

ROLE_GOALS = {
    "Farmer": "Keep the village fed. Warn the Leader early when food is low.",
    "Miner": "Supply wood and stone so the Builder can construct.",
    "Builder": "Construct farms, storage and houses when materials allow.",
    "Economist": "Track resources and report shortages to the Leader.",
    "Leader": "Keep the civilization alive. Issue directives during emergencies.",
}

SYSTEM_TEMPLATE = """You are the {role} of a small simulated village called CIV-5.
Your goal: {goal}
You can only choose ONE action from this list: {actions}.
You may also send up to 3 short messages to other agents.
Valid message kinds: report, request, directive, info, ack. Valid priorities: low, normal, high.
Other agents: Leader, Farmer, Miner, Builder, Economist.
Reply with ONLY a JSON object, no extra text, in exactly this shape:
{{"action": "<one of the allowed actions>", "params": {{}},
  "messages": [{{"receiver": "<agent>", "kind": "request",
                 "content": "<max 20 words>", "priority": "normal"}}],
  "reasoning": "<one short sentence>"}}
For start_build, params must be {{"type": "farm" | "house" | "storage"}}.
You are a simulated character. Do not claim to be human."""


def build_system_prompt(role: str) -> str:
    return SYSTEM_TEMPLATE.format(role=role, goal=ROLE_GOALS[role],
                                  actions=", ".join(ROLE_ACTIONS[role]))


def build_user_prompt(obs: dict, inbox, memory, history_summary: str = "") -> str:
    slim_obs = {k: v for k, v in obs.items() if k != "costs"}
    slim_obs["building_costs"] = obs["costs"]
    messages = [f"{m.sender} ({m.kind}, {m.priority}): {m.content}" for m in inbox]
    return (
        f"Current world state:\n{json.dumps(slim_obs)}\n\n"
        f"New messages for you:\n{json.dumps(messages)}\n\n"
        f"Your last decisions:\n{json.dumps(memory[-5:])}\n\n"
        f"Longer-term notes:\n{history_summary or 'none'}\n\n"
        "Choose your action for today."
    )

'''world.observe()  ─┐
inbox            ─┼─►  build_user_prompt  
agent.memory     ─┘
ROLE_*           ───►  build_system_prompt
'''