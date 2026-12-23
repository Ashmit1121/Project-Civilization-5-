"""Leader: reviews reports and issues directives during emergencies."""
from agents.base_agent import BaseAgent, Decision
from simulation.actions import Action
class Leader(BaseAgent):
    role = "Leader"                                #Defining the Role as leader
    def __init__(self, name=None):                  #Initializing the Leader Class
        super().__init__(name)
        self.alert = False                          
    def decide(self, obs, inbox):
        food = obs["resources"]["food"]
        need = obs["daily_food_need"]
        low = food < 2 * need
        for m in inbox:                       # reports and requests also count
            if m.kind == "report" and m.data.get("status") == "LOW":
                low = True
            if m.kind == "request" and m.sender == "Farmer":
                low = True
            msgs = []
        if low and not self.alert:
            self.alert = True
            msgs += [
                self.say("Economist", "request",
                         "Review current food consumption and available resources.", "high"),
                self.say("Farmer", "directive", "prioritize_food", "high"),
                self.say("Miner", "directive", "gather_wood", "high"),
                self.say("Builder", "directive", "build_farm", "high"),
            ]
            reason = "food emergency declared"
        elif not low and self.alert:
            self.alert = False
            msgs += [self.say(n, "directive", "normal")
                     for n in ("Farmer", "Miner", "Builder")]
            reason = "emergency over, back to normal"
        else:
            reason = "no change"
        return Decision(Action("review"), msgs, reason)