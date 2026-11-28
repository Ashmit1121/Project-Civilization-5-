"""Random daily events. Uses a seeded generator so runs are reproducible."""
import random


class EventSystem:
    def __init__(self, cfg):
        self.cfg = cfg
        self.rng = random.Random(cfg.seed)
        self.days_left = 0                 # days remaining in the current drought

    def roll_daily_events(self, world) -> None:
        if self.days_left > 0:             # a drought is already running
            self.days_left -= 1
            world.drought_today = True
            world.log("DROUGHT continues: farm output reduced")
        elif self.rng.random() < self.cfg.drought_chance:
            self.days_left = self.cfg.drought_days - 1
            world.drought_today = True
            world.log(f"DROUGHT begins: lasts {self.cfg.drought_days} days, "
                      f"farm output x{self.cfg.drought_multiplier}")
        else:
            world.drought_today = False
