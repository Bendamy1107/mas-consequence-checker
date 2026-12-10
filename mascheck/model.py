"""Multi-agent model of a small water-tank cyber-physical system.

The plant is a single storage tank, loosely inspired by the first stage of a
water treatment process. Five agents interact every time step:

    Sensor(s)   -> report the tank level
    Controller  -> opens or closes the inflow valve based on the sensor reading
    Supervisor  -> raises a high-level alarm on the operator's display
    Operator    -> reacts to an alarm (one step later) by stopping the inflow
    Valve/Plant -> physics: open valve adds water, demand removes water

An attacker may compromise any subset of {sensor, controller, supervisor}.
A compromised agent behaves nondeterministically (the attacker chooses its
output every step), which is how a model checker explores *all* attacks.

Mitigations are optional design features that can be switched on to compare
how well they block harmful consequence pathways.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product
from typing import FrozenSet, Iterator, List, Tuple

# Plant constants (discrete tank levels 0..MAX_LEVEL)
MAX_LEVEL = 10          # level at which the tank overflows
LOW_SETPOINT = 3        # controller opens the inflow valve at or below this reading
HIGH_SETPOINT = 8       # controller closes the inflow valve at or above this reading
ALARM_LEVEL = 9         # supervisor raises a high-level alarm at or above this reading
INTERLOCK_LEVEL = 9     # independent high-level interlock trips at this true level
LOW_INTERLOCK_LEVEL = 1 # independent low-level interlock trips at this true level
INFLOW = 2              # water added per step when the valve is open
DEMAND = 1              # water consumed per step while the tank is not empty

AGENTS = ("sensor", "controller", "supervisor")


@dataclass(frozen=True)
class Config:
    """A threat scenario plus a set of mitigations."""

    compromised: FrozenSet[str] = frozenset()
    interlock: bool = False          # M1: independent high-level switch closes the valve
    redundant_sensor: bool = False   # M2: controller uses the higher of two sensors
    independent_alarm: bool = False  # M3: supervisor reads the second sensor, not the first
    low_interlock: bool = False      # M4: independent low-level switch forces the valve open
    operator_delay: int = 1          # steps between an alarm and the operator's response

    def label(self) -> str:
        attack = "+".join(sorted(self.compromised)) or "none"
        mits = [name for name, on in (
            ("interlock", self.interlock),
            ("redundant_sensor", self.redundant_sensor),
            ("independent_alarm", self.independent_alarm),
            ("low_interlock", self.low_interlock),
        ) if on]
        return f"attack={attack}; mitigations={'+'.join(mits) or 'none'}"


@dataclass(frozen=True)
class State:
    level: int = 5
    valve_open: bool = False
    alarm: bool = False
    alarm_steps: int = 0          # consecutive steps the alarm has been raised
    operator_stopped: bool = False
    alarm_seen: bool = False      # has an alarm ever been raised on this path?

    @property
    def overflow(self) -> bool:
        return self.level >= MAX_LEVEL

    @property
    def empty(self) -> bool:
        return self.level <= 0


@dataclass(frozen=True)
class StepRecord:
    """What every agent did in one transition (used to explain pathways)."""

    true_level: int
    sensor_reading: int
    second_reading: int | None
    controller_input: int
    command_open: bool
    alarm: bool
    operator_stopped: bool
    interlock_tripped: bool
    valve_open: bool
    new_level: int
    compromised: FrozenSet[str] = field(default_factory=frozenset)


def _honest_command(reading: int, currently_open: bool) -> bool:
    if reading <= LOW_SETPOINT:
        return True
    if reading >= HIGH_SETPOINT:
        return False
    return currently_open


def successors(state: State, cfg: Config) -> Iterator[Tuple[State, StepRecord]]:
    """Enumerate every next state, one per attacker choice."""
    if state.overflow or state.empty:
        return  # consequence states are terminal

    true = state.level
    sensor_choices = range(MAX_LEVEL + 1) if "sensor" in cfg.compromised else [true]
    command_choices = [True, False] if "controller" in cfg.compromised else [None]

    for reading, forced_command in product(sensor_choices, command_choices):
        second = true if (cfg.redundant_sensor or cfg.independent_alarm) else None

        controller_input = max(reading, second) if (cfg.redundant_sensor and second is not None) else reading
        if forced_command is None:
            command_open = _honest_command(controller_input, state.valve_open)
        else:
            command_open = forced_command

        supervisor_input = second if (cfg.independent_alarm and second is not None) else reading
        alarm = False if "supervisor" in cfg.compromised else supervisor_input >= ALARM_LEVEL
        # Capped so the state space stays finite: only "has it lasted operator_delay steps?" matters.
        alarm_steps = min(state.alarm_steps + 1, cfg.operator_delay) if alarm else 0

        # The operator responds to an alarm that has been visible for operator_delay steps.
        operator_stopped = state.operator_stopped or (
            state.alarm and state.alarm_steps >= cfg.operator_delay
        )

        valve_open = command_open and not operator_stopped
        interlock_tripped = cfg.interlock and true >= INTERLOCK_LEVEL
        if interlock_tripped:
            valve_open = False
        elif cfg.low_interlock and true <= LOW_INTERLOCK_LEVEL:
            interlock_tripped = True
            valve_open = True

        new_level = true + (INFLOW if valve_open else 0) - (DEMAND if true > 0 else 0)
        new_level = max(0, min(MAX_LEVEL, new_level))

        nxt = State(
            level=new_level,
            valve_open=valve_open,
            alarm=alarm,
            alarm_steps=alarm_steps,
            operator_stopped=operator_stopped,
            alarm_seen=state.alarm_seen or alarm,
        )
        record = StepRecord(
            true_level=true,
            sensor_reading=reading,
            second_reading=second,
            controller_input=controller_input,
            command_open=command_open,
            alarm=alarm,
            operator_stopped=operator_stopped,
            interlock_tripped=interlock_tripped,
            valve_open=valve_open,
            new_level=new_level,
            compromised=cfg.compromised,
        )
        yield nxt, record


def explain(step_no: int, rec: StepRecord) -> List[str]:
    """Turn one transition into a short agent-by-agent narrative."""
    lines = []
    tag = " (COMPROMISED)" if "sensor" in rec.compromised else ""
    lines.append(f"Step {step_no}: true level {rec.true_level}; sensor{tag} reports {rec.sensor_reading}"
                 + (f", second sensor reports {rec.second_reading}" if rec.second_reading is not None else ""))
    tag = " (COMPROMISED)" if "controller" in rec.compromised else ""
    lines.append(f"  controller{tag} sees {rec.controller_input} and commands valve {'OPEN' if rec.command_open else 'CLOSED'}")
    tag = " (COMPROMISED)" if "supervisor" in rec.compromised else ""
    lines.append(f"  supervisor{tag} alarm: {'RAISED' if rec.alarm else 'none'}; operator stop: {'yes' if rec.operator_stopped else 'no'}"
                 + ("; interlock TRIPPED" if rec.interlock_tripped else ""))
    lines.append(f"  valve {'open' if rec.valve_open else 'closed'} -> tank level becomes {rec.new_level}")
    return lines
