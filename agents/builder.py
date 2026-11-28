"""Builder: constructs farms, storage and houses from available materials."""
from agents.base_agent import BaseAgent, Decision
from simulation.actions import Action


class Builder(BaseAgent):
    role = "Builder"

    def choose_target(self, obs):
        """Own priority: expand housing and storage. Only an emergency
        directive from the Leader makes the Builder build a farm first."""
        b = obs["buildings"]
        if self.directive == "build_farm":
            return "farm"
        if b["house"] < 4:
            return "house"
        if b["storage"] < 1:
            return "storage"
        return "farm"

    def decide(self, obs, inbox):
        self.read_directive(inbox)
        if obs["project"] is not None:
            return Decision(Action("work_build"), [], "continue current project")

        target = self.choose_target(obs)
        cost = obs["costs"][target]
        res = obs["resources"]
        if res["wood"] >= cost["wood"] and res["stone"] >= cost["stone"]:
            return Decision(Action("start_build", {"type": target}), [],
                            f"materials available for {target}")

        short_w = max(0, cost["wood"] - res["wood"])
        short_s = max(0, cost["stone"] - res["stone"])
        msg = self.say("Miner", "request",
                       f"Need {short_w} wood and {short_s} stone for a {target}.",
                       data={"wood": short_w, "stone": short_s, "building": target})
        return Decision(Action("rest"), [msg], f"waiting for materials for {target}")
