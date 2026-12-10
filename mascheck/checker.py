"""A small explicit-state model checker.

It explores every reachable state of the multi-agent model with breadth-first
search, so the first violating state it finds is reached by a *shortest*
counterexample. Each counterexample is reported as a consequence pathway:
the sequence of agent actions that carries an attack to physical harm.

Properties checked (all are safety properties, i.e. "bad state never reached"):

  P1  No overflow            AG !(level >= MAX_LEVEL)
  P2  No silent overflow     AG !(overflow AND no alarm was ever raised)
  P3  No loss of supply      AG !(level == 0)
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

from .model import Config, State, StepRecord, successors

Predicate = Callable[[State], bool]

PROPERTIES: Dict[str, Tuple[str, Predicate]] = {
    "P1": ("No overflow", lambda s: s.overflow),
    "P2": ("No silent (undetected) overflow", lambda s: s.overflow and not s.alarm_seen),
    "P3": ("No loss of supply (empty tank)", lambda s: s.empty),
}


@dataclass
class Result:
    prop: str
    description: str
    holds: bool
    states_explored: int
    pathway: Optional[List[StepRecord]] = None

    @property
    def steps_to_harm(self) -> Optional[int]:
        return None if self.pathway is None else len(self.pathway)


def check(cfg: Config, prop: str, initial: State = State()) -> Result:
    description, bad = PROPERTIES[prop]
    parent: Dict[State, Tuple[Optional[State], Optional[StepRecord]]] = {initial: (None, None)}
    queue = deque([initial])

    while queue:
        state = queue.popleft()
        if bad(state):
            return Result(prop, description, False, len(parent), _trace(parent, state))
        for nxt, record in successors(state, cfg):
            if nxt not in parent:
                parent[nxt] = (state, record)
                queue.append(nxt)

    return Result(prop, description, True, len(parent))


def _trace(parent, state: State) -> List[StepRecord]:
    steps: List[StepRecord] = []
    while True:
        prev, record = parent[state]
        if prev is None:
            break
        steps.append(record)
        state = prev
    return list(reversed(steps))
