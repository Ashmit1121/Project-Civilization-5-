"""Random daily events. Uses a seeded generator so runs are reproducible."""
import random
class EventSystem:
    def __init__(self, cfg):
        self.cfg = cfg
        self.rng = random.Random(cfg.seed)
    def roll_daily_events(self, world) -> None:
        world.drought_today = self.rng.random() < self.cfg.drought_chance
        if world.drought_today:
            world.log("DROUGHT: farm output halved today")