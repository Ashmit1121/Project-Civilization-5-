from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class Config:
    seed: int = 987345
    days: int = 10

    # --- starting world ---
    start_food: int = 20
    start_wood: int = 20
    start_stone: int = 10
    start_population: int = 8      # 5 agents + 3 ordinary settlers
    collapse_population: int = 5   # below this the civilization has collapsed
    start_houses: int = 2
    start_farms: int = 1
    start_storages: int = 0

    # --- capacities ---
    house_capacity: int = 4
    base_storage: int = 50         # per resource type
    storage_bonus: int = 50        # per Storage building

    # --- production / consumption ---
    food_per_person: int = 1
    farmer_base_yield: int = 6
    farm_bonus: int = 3            # extra food per farm building
    miner_stone_yield: int = 5
    miner_wood_yield: int = 6

    # --- buildings: wood, stone, work-days ---
    costs: dict = field(default_factory=lambda: {
        "farm":    {"wood": 10, "stone": 2,  "days": 2},
        "house":   {"wood": 12, "stone": 6,  "days": 3},
        "storage": {"wood": 15, "stone": 10, "days": 3},
    })

    # --- events ---
    drought_chance: float = 0.10   # chance per day
    drought_multiplier: float = 0.5
    drought_days: int = 1

    # --- experiment switches (all ON in the normal game) ---
    leader_enabled: bool = True
    messaging_enabled: bool = True
    disabled_agents: tuple = ()    # e.g. ("Farmer",)


DEFAULT = Config()


def with_changes(cfg: Config, **changes) -> Config:
    """Return a modified copy of a Config (frozen dataclasses cannot be edited)."""
    return replace(cfg, **changes)

# Deadly droughts: rare (10%) but long and severe.
HARSH = with_changes(DEFAULT, days=30, drought_days=4, drought_multiplier=0.25)

'''How it flows through the project
main.py passes DEFAULT to SimulationEngine.
The engine gives it to WorldState, which stores it as world.cfg and uses it for starting values and capacities.
ActionExecutor reads it as self.cfg for yields, costs and the drought multiplier.
EventSystem uses seed and drought_chance.
Agents see the costs through obs["costs"].'''