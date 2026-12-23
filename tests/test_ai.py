from agents.farmer import Farmer
from agents.llm_agent import LLMAgent
from ai.llm_client import FakeLLMClient
good = '{"action": "farm_food", "params": {}, "messages": [], "reasoning": "feed village"}'
agent = LLMAgent(Farmer(), FakeLLMClient([good, "oops"]))   # 1st reply valid, 2nd invalid
# put it into the engine in place of the rule-based Farmer, run 2 days, then:


print(agent.llm_ok, agent.fallbacks)    # -> 1 1