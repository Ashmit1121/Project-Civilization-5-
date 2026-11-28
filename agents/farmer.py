"""Farmer: produces food and warns the Leader when reserves run low."""
from agents.base_agent import BaseAgent, Decision
from simulation.actions import Action


class Farmer(BaseAgent):
    role = "Farmer"

    def __init__(self, name=None):
        super().__init__(name)
        self.warned = False          # avoid spamming the Leader every day

    def decide(self, obs, inbox):
        self.read_directive(inbox)
        food = obs["resources"]["food"]
        cap = obs["storage_capacity"]
        need = obs["daily_food_need"]
        messages = []

        low = food < 2 * need
        if low and not self.warned:
            messages.append(self.say(
                "Leader", "request",
                "Our food reserves are becoming insufficient.",
                priority="high", data={"food": food, "need": need}))
            self.warned = True
        elif not low:
            self.warned = False

        if food >= 0.9 * cap:
            return Decision(Action("rest"), messages, "storage almost full")
        return Decision(Action("farm_food"), messages, "keep the village fed")
