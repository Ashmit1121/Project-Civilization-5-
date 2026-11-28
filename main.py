from config import DEFAULT
from simulation.engine import SimulationEngine
from config import HARSH


def print_day(snap):
    r = snap["resources"]
    b = snap["buildings"]
    print(f"Day {snap['day']:>2} | food {r['food']:>3} wood {r['wood']:>3} "
          f"stone {r['stone']:>3} | pop {snap['population']} | "
          f"houses {b['house']} farms {b['farm']} storage {b['storage']}")


if __name__ == "__main__":
    engine = SimulationEngine(HARSH).run()
    for snap in engine.history:
        print_day(snap)
    print("\nEvent log:")
    for line in engine.world.event_log:
        print("  ", line)
    print("\nCollapsed!" if engine.collapsed else "\nCivilization survived.")
