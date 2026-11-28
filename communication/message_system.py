#Direct-message bus between agents
from dataclasses import dataclass, field
from typing import List,Dict

VALID_KINDS={"report","request","directive","info","ack"}
VALID_PRIORITY={"high","normal","low"}

@dataclass
class Message:
    sender:str
    receiver:str
    kind:str
    content:str
    priority:str= "normal"
    days:int=0
    data:dict =field(default_factory=dict)

    def __post_init__(self):
        if self.kind not in VALID_KINDS:
             raise ValueError(f"Not in the kinds list{self.kind}")
        if self.priority not in VALID_PRIORITY:
             raise ValueError(f"Not in priority list{self.priority}")

#Stores undelivered messages per agent plus a permanent history.
class MessageBus:
    def __init__(self,agent_names:List[str],enabled:bool=True):
        self.enabled=enabled;
        self.day=0;
        self._inboxes:Dict[str,List[Message]] = {n:[]  for n in agent_names}
        self.history:list[Message]=[]

    def send(self,msg:Message):
        if not self.enabled:
            return                       # Experiment D: communication switched off
        msg.day=self.day
        self.history.append(msg)
        targets=list(self._inboxes) if msg.receiver=="ALL" else [msg.receiver]
        for name in targets:
            if name in self._inboxes and name!=msg.sender:
                self._inboxes[name].append(msg)

#Return and clear an agent's unread messages (high priority first).
    def pop_inbox(self,name:str):
        order={"high":0,"normal":1,"low":2}
        msgs=sorted(self._inboxes.get(name,[]),key=lambda m: order[m.priority])
        self._inboxes[name]=[]
        return msgs

