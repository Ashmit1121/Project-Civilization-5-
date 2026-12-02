"""LLMAgent: wraps a rule-based agent and lets an LLM make its decisions.

If the LLM fails for ANY reason, the wrapped rule-based agent decides instead.
That makes the simulation robust and lets you convert agents one at a time.
"""
from agents.base_agent import BaseAgent, Decision
from ai.decision_parser import DecisionError, parse_decision
from ai.llm_client import LLMError
from ai.prompts import build_system_prompt, build_user_prompt


class LLMAgent(BaseAgent):
    def __init__(self, rule_agent: BaseAgent, client, history_provider=None):
        super().__init__(rule_agent.name)
        self.role = rule_agent.role
        self.rule_agent = rule_agent
        self.client = client
        self.history_provider = history_provider   
        self.llm_ok = 0
        self.fallbacks = 0

    def decide(self, obs, inbox) -> Decision:
        self.read_directive(inbox)
        system = build_system_prompt(self.role)
        notes = self.history_provider(self.name) if self.history_provider else ""
        user = build_user_prompt(obs, inbox, self.memory, notes)
        try:
            raw = self.client.complete(system, user)
            decision = parse_decision(raw, self.role, self.name)
            self.llm_ok += 1
            return decision
        except (LLMError, DecisionError) as exc:
            self.fallbacks += 1
            fallback = self.rule_agent.decide(obs, inbox)
            fallback.reasoning = f"[fallback: {exc}] {fallback.reasoning}"
            return fallback

'''
engine calls decide()
   │
   ├─ build prompts  (prompts.py)
   ├─ ask the AI     (llm_client.py)
   ├─ check reply    (decision_parser.py)
   │
   ├─ good ─────────► return the AI's Decision      llm_ok + 1
   └─ any failure ──► rule-based Farmer decides      fallbacks + 1
'''