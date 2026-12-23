"""Run CIV-5 for N days and print a readable report."""
from agents.builder import Builder
from agents.economist import Economist
from agents.farmer import Farmer
from agents.leader import Leader
from agents.llm_agent import LLMAgent
from agents.miner import Miner
from ai.llm_client import make_client_from_env
from ai.llm_client import OpenAICompatibleClient
from config import HARSH
from simulation.engine import SimulationEngine

CFG = HARSH
LLM_ROLES = {"Farmer","Builder"}      # agents driven by the LLM; add more names to convert them


def build_agents(client):
    """Same turn order as the engine's default, but some agents get an LLM brain."""
    agents = []
    for agent in [Economist(), Leader(), Farmer(), Miner(), Builder()]:
        if agent.name in LLM_ROLES:
            agent = LLMAgent(agent, client)
        agents.append(agent)
    return agents


def print_day(snap):
    r = snap["resources"]
    b = snap["buildings"]
    print(f"Day {snap['day']:>2} | food {r['food']:>3} wood {r['wood']:>3} "
          f"stone {r['stone']:>3} | pop {snap['population']} | "
          f"houses {b['house']} farms {b['farm']} storage {b['storage']}")


if __name__ == "__main__":
    client = OpenAICompatibleClient(OpenAICompatibleClient)                   # fake unless LLM_PROVIDER is set
    agents = build_agents(client)
    engine = SimulationEngine(CFG, agents=agents).run()
    for row in engine.turn_log:
        if "[fallback]" in row["reasoning"]:
            print(row["day"],row["agent"], row["reasoning"])
    for snap in engine.history:
        print_day(snap)
    print("\nEvent log:")
    for line in engine.world.event_log:
        print("  ", line)
    print("\nLLM usage:")
    for a in agents:
        if isinstance(a, LLMAgent):
            print(f"   {a.name}: {a.llm_ok} LLM decisions, {a.fallbacks} fallbacks")
    print("\nCollapsed!" if engine.collapsed else "\nCivilization survived.")