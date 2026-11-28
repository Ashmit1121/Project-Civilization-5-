'''The AI stays in Python, in the agent. The chain looks like this:

The agent (rule-based or LLM-driven) picks chop_wood.
The executor and translator turn that into a task message.
The bot does the walking and digging in the game.
The bot reports back success or failure.
The agent sees the result on its next turn.'''

from dataclasses import dataclass,field

@dataclass
class Action:
    name:str
    params:dict=field(default_factory=dict)

@dataclass
class Result:
    ok:bool
    summary:str

class ActionExecutor:
    def __init__(self, world):
        self.world=world 
        self.cfg=world.cfg
        self.handlers={
            "farm_food":self._farm_food,
            "mine_stone":self._mine_stone,
            "chop_wood":self._chop_wood,
            "start_build":self._start_build,
            "work_build":self._work_build,
            "audit":self._noop,
            "review":self._noop,
            "rest":self._noop,
        }

    def execute(self,agent_name:str,action=Action):
        handler=self.handlers.get(action.name)
        if handler is None:
            return Result(False,f"Unknown action name{action.name}")
        try:
             return handler(action.params)
        except (KeyError,ValueError) as exc:
            return Result(False,f"Unknown params{exc}")

    def _farm_food(self, p):
        w = self.world
        amount = w.expected_food_production()
        if w.drought_today:
            amount = int(amount * self.cfg.drought_multiplier)
        stored = w.add("food", amount)
        note = " (drought)" if w.drought_today else ""
        return Result(True, f"harvested {amount} food{note}, stored {stored}")

    def _mine_stone(self, p):
        stored = self.world.add("stone", self.cfg.miner_stone_yield)
        return Result(True, f"mined stone, stored {stored}")

    def _chop_wood(self, p):
        stored = self.world.add("wood", self.cfg.miner_wood_yield)
        return Result(True, f"chopped wood, stored {stored}")

    def _start_build(self, p):
        w = self.world
        kind = p["type"]
        if kind not in self.cfg.costs:
            raise ValueError(f"unknown building type '{kind}'")
        if w.project is not None:
            return Result(False, "a project is already in progress")
        cost = self.cfg.costs[kind]
        if not w.can_afford(cost):
            return Result(False, f"cannot afford {kind} "
                                 f"(needs {cost['wood']}w/{cost['stone']}s)")
        w.spend(cost)
        w.project = {"type": kind, "days_left": cost["days"]}
        w.log(f"started building a {kind}")
        return Result(True, f"started {kind}")

    def _work_build(self, p):
        w = self.world
        if w.project is None:
            return Result(False, "no project to work on")
        w.project["days_left"] -= 1
        if w.project["days_left"] <= 0:
            kind = w.project["type"]
            w.buildings[kind] += 1
            w.project = None
            w.log(f"completed a {kind}")
            return Result(True, f"completed {kind}")
        return Result(True, f"worked on {w.project['type']}, "
                            f"{w.project['days_left']} day(s) left")

    def _noop(self, p):
        return Result(True, "no world change")      