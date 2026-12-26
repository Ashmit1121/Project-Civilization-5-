"""The simulation engine: runs the daily loop (Chapter 6 and 14)."""
from agents.economist import Economist
from agents.farmer import Farmer
from agents.leader import Leader
from agents.miner import Miner
from agents.builder import Builder
from communication.message_system import MessageBus
from config import Config, DEFAULT
from simulation.actions import ActionExecutor
from simulation.events import EventSystem
from world.world_state import WorldState
from tqdm import tqdm
def build_agents(cfg: Config):
    """Turn order matters: Economist reports first, then Leader reacts, then workers."""
    order = [Economist(), Leader(), Farmer(), Miner(), Builder()]
    skip = set(cfg.disabled_agents)
    if not cfg.leader_enabled:
        skip.add("Leader")
    return [a for a in order if a.name not in skip]
class SimulationEngine:
    def __init__(self, cfg: Config = DEFAULT, agents=None, db=None):
        self.cfg = cfg
        self.world = WorldState(cfg)
        self.agents = agents if agents is not None else build_agents(cfg)
        self.bus = MessageBus([a.name for a in self.agents], cfg.messaging_enabled)
        self.executor = ActionExecutor(self.world)
        self.events = EventSystem(cfg)
        self.db = db                      # optional SQLite store (Chapter 9)
        self.history = []                 # one snapshot per day
        self.turn_log = []                # one row per agent action
        self.collapsed = False
        self.stats = {"food_produced": 0, "actions": 0, "actions_ok": 0}
    # -----------------------------------------------------------------
    def run(self, days: int = None):
        for _ in tqdm(range(days or self.cfg.days),desc="Days",total=30):
            self.run_one_day()
            if self.collapsed:
                break
        return self
    def run_one_day(self):
        w = self.world
        w.day += 1
        self.bus.day = w.day
        self.events.roll_daily_events(w)
        food_before = w.resources["food"]
        for agent in self.agents:
            inbox = self.bus.pop_inbox(agent.name)
            decision = agent.decide(w.observe(), inbox)
            result = self.executor.execute(agent.name, decision.action)
            for msg in decision.messages:
                self.bus.send(msg)
                if self.db and self.bus.enabled:
                    self.db.save_message(msg)
            agent.remember(w.day, decision.action, result)
            self.stats["actions"] += 1
            self.stats["actions_ok"] += int(result.ok)
            row = {"day": w.day, "agent": agent.name, "action": decision.action.name,
                   "ok": result.ok, "summary": result.summary,
                   "reasoning": decision.reasoning}
            self.turn_log.append(row)
            if self.db:
                self.db.save_decision(row)
        self.stats["food_produced"] += max(0, w.resources["food"] - food_before)
        self.end_of_day()
        snap = w.snapshot()
        snap["messages_total"] = len(self.bus.history)
        self.history.append(snap)
        if self.db:
            self.db.save_snapshot(snap)
    def end_of_day(self):
        w = self.world
        need = w.daily_food_need()
        if w.resources["food"] >= need:
            w.resources["food"] -= need
            w.starved_days = 0
        else:
            unfed = need - w.resources["food"]
            w.resources["food"] = 0
            w.starved_days += 1
            w.population -= 1
            w.log(f"FAMINE: {unfed} settlers unfed, 1 settler died")
        if w.population < self.cfg.collapse_population:
            self.collapsed = True
            w.log("COLLAPSE: population below minimum")