from config import DEFAULT
from world.world_state import WorldState
w = WorldState(DEFAULT)
print(w.resources, w.buildings, w.population)
print("storage cap", w.storage_capacity(), "housing", w.housing_capacity())
print("stored:", w.add("food", 1000), "-> food", w.resources["food"])
print("can afford farm?", w.can_afford({"wood": 10, "stone": 2}))