from dataclasses import dataclass,field
from typing import List
from communication.message_system import Message
from simulation.actions import Action 

@dataclass
class Decision:
    action:Action
    messages:List[Message]=field(default_factory=list)
    reasoning:str=" "

class BaseAgent:
    role="agent"
    MEMORY_LIMIT=20

    def __init__(self,name:str=None):
        self.name=name or self.role
        self.memory=[]
        self.directive=None #most recent order from the leader

    def decide(self,obs:dict,inbox:List[Message]): #will return in form of decision class tempelate.
        raise NotImplementedError(" yYou haven't implemented the details of agent in this:") #every agent will override it.

    def remember(self,day:int,action:Action,result):
        status="OK" if result.ok else "FAILED"
        self.memory.append(f"Day {day}: {action.name} -> {status} ({result.summary})") #Day 3: farm_food -> OK (harvested 9 food, stored 9)
        self.memory=self.memory[-self.MEMORY_LIMIT:]

    def read_directive(self,inbox:list[Message]):
        for msg in inbox:
            if msg.kind=="directive":
                self.directive=msg.content

    def say(self, receiver, kind, content, priority="normal", data=None):
        return Message(self.name, receiver, kind, content, priority, data=data or {}) #self.say("Leader", "request", "Food is low", priority="high")
         #it doesn't take sender name again and again.
