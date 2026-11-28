"""Miner: gathers stone and wood for the Builder."""
from agents.base_agent import BaseAgent, Decision
from simulation.actions import Action

TARGET_WOOD = 20
TARGET_STONE = 12


class Miner(BaseAgent):
    role = "Miner"

    def __init__(self, name=None):
        super().__init__(name)
        self.requested = None        # latest material request from the Builder

    def decide(self, obs, inbox):
        self.read_directive(inbox)
        for m in inbox:
            if m.kind == "request" and m.sender == "Builder":
                self.requested = m.data
        wood = obs["resources"]["wood"]
        stone = obs["resources"]["stone"]

        if self.directive == "gather_wood":
            return Decision(Action("chop_wood"), [], "Leader asked for wood")


        if self.requested:                       # peer cooperation: help the Builder
            need_wood = self.requested.get("wood", 0)
            need_stone = self.requested.get("stone", 0)
            pick = "chop_wood" if need_wood >= need_stone else "mine_stone"
            if need_wood or need_stone:
                self.requested = None
                return Decision(Action(pick), [], "answering the Builder's request")
        need_wood = max(0, TARGET_WOOD - wood)
        need_stone = max(0, TARGET_STONE - stone)
        if need_wood == 0 and need_stone == 0:
            pick = "chop_wood" if wood <= stone * 2 else "mine_stone"
        else:
            pick = "chop_wood" if need_wood >= need_stone else "mine_stone"
        return Decision(Action(pick), [], f"short of wood={need_wood}, stone={need_stone}")
