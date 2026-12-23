from config import DEFAULT
from world.world_state import WorldState
from simulation.actions import ActionExecutor
from agents.farmer import Farmer
from agents.builder import Builder
w = WorldState(DEFAULT)
ex = ActionExecutor(w)
farmer, builder = Farmer(), Builder()
d = farmer.decide(w.observe(), [])
print("Farmer proposes:", d.action.name, "|", d.reasoning)
print("Result:", ex.execute("Farmer", d.action))
print("food now", w.resources["food"])
d = builder.decide(w.observe(), [])
print("Builder proposes:", d.action.name, d.action.params)
print("Result:", ex.execute("Builder", d.action))
print("wood/stone now", w.resources["wood"], w.resources["stone"], "project:", w.project)