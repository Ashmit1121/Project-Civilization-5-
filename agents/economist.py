"""Economist: audits resources every day and reports to the Leader."""
from agents.base_agent import BaseAgent, Decision
from simulation.actions import Action
class Economist(BaseAgent):
    role = "Economist"
    def decide(self, obs, inbox):
        food = obs["resources"]["food"]
        need = obs["daily_food_need"]
        prod = obs["expected_food_production"]
        net = prod - need
        status = "LOW" if food < 2 * need else "OK"
        days_left = "unlimited" if net >= 0 else round(food / -net, 1)
        text = (f"Food {food}, daily need {need}, expected production {prod} "
                f"(net {net:+d}). Status: {status}.")
        msg = self.say("Leader", "report", text,
                       priority="high" if status == "LOW" else "low",
                       data={"status": status, "net": net, "days_left": days_left})
        return Decision(Action("audit"), [msg], "daily audit")