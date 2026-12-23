"""The single source of truth for the simulated world (Chapter 6)."""
from config import Config
class WorldState:
    RESOURCES = ("food", "wood", "stone")
    BUILDINGS = ("house", "farm", "storage")
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.day = 0
        self.population = cfg.start_population
        self.resources = {"food": cfg.start_food, "wood": cfg.start_wood,
                          "stone": cfg.start_stone}
        self.buildings = {"house": cfg.start_houses, "farm": cfg.start_farms,
                          "storage": cfg.start_storages}
        self.project = None          # {"type": "farm", "days_left": 2} or None
        self.drought_today = False
        self.starved_days = 0        # consecutive days with a food shortage
        self.event_log = []          # human-readable strings
    # ---------- derived values ---------
    def storage_capacity(self) -> int:
        return self.cfg.base_storage + self.cfg.storage_bonus * self.buildings["storage"]
    def housing_capacity(self) -> int:
        return self.cfg.house_capacity * self.buildings["house"]
    def daily_food_need(self) -> int:
        return self.population * self.cfg.food_per_person
    def expected_food_production(self) -> int:
        return self.cfg.farmer_base_yield + self.cfg.farm_bonus * self.buildings["farm"]
    # ---------- controlled mutation (only the executor should call these) ---------
    def add(self, resource: str, amount: int) -> int:
        """Add resource, respecting storage capacity. Returns the amount actually stored."""
        space = self.storage_capacity() - self.resources[resource]
        stored = max(0, min(amount, space))
        self.resources[resource] += stored
        return stored
    def can_afford(self, cost: dict) -> bool:
        return all(self.resources[r] >= cost.get(r, 0) for r in ("wood", "stone")) #In this line we loop into the wood,stone and then for the variable r we get the cost using cost.get(r,0) here as we are using get(r,0) it will replace all None values with 0 and as we are using all here it gives out true only if all conditions are true 
    def spend(self, cost: dict) -> None:
        if not self.can_afford(cost):
            raise ValueError("Cannot afford cost; check can_afford() first") # If we cannot afford to 
        for r in ("wood", "stone"):
            self.resources[r] -= cost.get(r, 0)
    def log(self, text: str) -> None:
        self.event_log.append(f"Day {self.day}: {text}")
    # ---------- read-only view handed to agents ---------
    def observe(self) -> dict:
        return {
            "day": self.day,
            "population": self.population,
            "housing_capacity": self.housing_capacity(),
            "resources": dict(self.resources),
            "storage_capacity": self.storage_capacity(),
            "buildings": dict(self.buildings),
            "project": dict(self.project) if self.project else None,
              "daily_food_need": self.daily_food_need(),
            "expected_food_production": self.expected_food_production(),
            "drought_today": self.drought_today,
            "costs": self.cfg.costs,
        }
    def snapshot(self) -> dict:
        s = self.observe()
        s["starved_days"] = self.starved_days
        return s