import time
from ai.llm_client import make_client_from_env
from ai.prompts import build_system_prompt, build_user_prompt
from config import DEFAULT
from world.world_state import WorldState

client = make_client_from_env()
print("client type:", type(client).__name__)
obs = WorldState(DEFAULT).observe()
memory = ["Day 1: farm_food -> OK (harvested 9 food, stored 9)"] * 5
user = build_user_prompt(obs, [], memory, "")
system = build_system_prompt("Farmer")
print("prompt characters:", len(system) + len(user))

for attempt in (1, 2):
    start = time.time()
    try:
        reply = client.complete(system, user)
    except Exception as exc:
        print(f"Call {attempt} FAILED after {time.time() - start:.1f}s: {exc}")
        continue
    print(f"Call {attempt} took {time.time() - start:.1f}s")
    print("  reply:", reply[:300])
print("tokens in/out:", getattr(client, "prompt_tokens", "-"), getattr(client, "completion_tokens", "-"))