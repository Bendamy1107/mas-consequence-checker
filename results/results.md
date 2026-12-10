# Results

Each cell shows whether the property holds. A violation shows the length of the shortest consequence pathway, in time steps from the start of the attack to the harmful state.

## Mitigations: none

| Compromised agents | P1 no overflow | P2 no silent overflow | P3 no loss of supply |
| --- | --- | --- | --- |
| none (normal operation) | holds | holds | holds |
| sensor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |
| controller | VIOLATED (5 steps) | holds | VIOLATED (5 steps) |
| supervisor | holds | holds | holds |
| controller + sensor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |
| sensor + supervisor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |
| controller + supervisor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |
| controller + sensor + supervisor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |

## Mitigations: interlock

| Compromised agents | P1 no overflow | P2 no silent overflow | P3 no loss of supply |
| --- | --- | --- | --- |
| none (normal operation) | holds | holds | holds |
| sensor | holds | holds | VIOLATED (5 steps) |
| controller | holds | holds | VIOLATED (5 steps) |
| supervisor | holds | holds | holds |
| controller + sensor | holds | holds | VIOLATED (5 steps) |
| sensor + supervisor | holds | holds | VIOLATED (5 steps) |
| controller + supervisor | holds | holds | VIOLATED (5 steps) |
| controller + sensor + supervisor | holds | holds | VIOLATED (5 steps) |

## Mitigations: redundant sensor

| Compromised agents | P1 no overflow | P2 no silent overflow | P3 no loss of supply |
| --- | --- | --- | --- |
| none (normal operation) | holds | holds | holds |
| sensor | holds | holds | VIOLATED (5 steps) |
| controller | VIOLATED (5 steps) | holds | VIOLATED (5 steps) |
| supervisor | holds | holds | holds |
| controller + sensor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |
| sensor + supervisor | holds | holds | VIOLATED (5 steps) |
| controller + supervisor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |
| controller + sensor + supervisor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |

## Mitigations: redundant sensor + independent alarm

| Compromised agents | P1 no overflow | P2 no silent overflow | P3 no loss of supply |
| --- | --- | --- | --- |
| none (normal operation) | holds | holds | holds |
| sensor | holds | holds | VIOLATED (5 steps) |
| controller | VIOLATED (5 steps) | holds | VIOLATED (5 steps) |
| supervisor | holds | holds | holds |
| controller + sensor | VIOLATED (5 steps) | holds | VIOLATED (5 steps) |
| sensor + supervisor | holds | holds | VIOLATED (5 steps) |
| controller + supervisor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |
| controller + sensor + supervisor | VIOLATED (5 steps) | VIOLATED (5 steps) | VIOLATED (5 steps) |

## Mitigations: high + low interlocks

| Compromised agents | P1 no overflow | P2 no silent overflow | P3 no loss of supply |
| --- | --- | --- | --- |
| none (normal operation) | holds | holds | holds |
| sensor | holds | holds | holds |
| controller | holds | holds | holds |
| supervisor | holds | holds | holds |
| controller + sensor | holds | holds | holds |
| sensor + supervisor | holds | holds | holds |
| controller + supervisor | holds | holds | holds |
| controller + sensor + supervisor | holds | holds | holds |

## Mitigations: all four

| Compromised agents | P1 no overflow | P2 no silent overflow | P3 no loss of supply |
| --- | --- | --- | --- |
| none (normal operation) | holds | holds | holds |
| sensor | holds | holds | holds |
| controller | holds | holds | holds |
| supervisor | holds | holds | holds |
| controller + sensor | holds | holds | holds |
| sensor + supervisor | holds | holds | holds |
| controller + supervisor | holds | holds | holds |
| controller + sensor + supervisor | holds | holds | holds |

## Example consequence pathways

### Compromised sensor, no mitigations, P2 (silent overflow)

```
Step 1: true level 5; sensor (COMPROMISED) reports 0
  controller sees 0 and commands valve OPEN
  supervisor alarm: none; operator stop: no
  valve open -> tank level becomes 6
Step 2: true level 6; sensor (COMPROMISED) reports 0
  controller sees 0 and commands valve OPEN
  supervisor alarm: none; operator stop: no
  valve open -> tank level becomes 7
Step 3: true level 7; sensor (COMPROMISED) reports 0
  controller sees 0 and commands valve OPEN
  supervisor alarm: none; operator stop: no
  valve open -> tank level becomes 8
Step 4: true level 8; sensor (COMPROMISED) reports 0
  controller sees 0 and commands valve OPEN
  supervisor alarm: none; operator stop: no
  valve open -> tank level becomes 9
Step 5: true level 9; sensor (COMPROMISED) reports 0
  controller sees 0 and commands valve OPEN
  supervisor alarm: none; operator stop: no
  valve open -> tank level becomes 10
```

### Compromised controller, no mitigations, P1 (overflow despite alarm)

```
Step 1: true level 5; sensor reports 5
  controller (COMPROMISED) sees 5 and commands valve OPEN
  supervisor alarm: none; operator stop: no
  valve open -> tank level becomes 6
Step 2: true level 6; sensor reports 6
  controller (COMPROMISED) sees 6 and commands valve OPEN
  supervisor alarm: none; operator stop: no
  valve open -> tank level becomes 7
Step 3: true level 7; sensor reports 7
  controller (COMPROMISED) sees 7 and commands valve OPEN
  supervisor alarm: none; operator stop: no
  valve open -> tank level becomes 8
Step 4: true level 8; sensor reports 8
  controller (COMPROMISED) sees 8 and commands valve OPEN
  supervisor alarm: none; operator stop: no
  valve open -> tank level becomes 9
Step 5: true level 9; sensor reports 9
  controller (COMPROMISED) sees 9 and commands valve OPEN
  supervisor alarm: RAISED; operator stop: no
  valve open -> tank level becomes 10
```

### Compromised sensor, interlock only, P3 (loss of supply)

```
Step 1: true level 5; sensor (COMPROMISED) reports 4
  controller sees 4 and commands valve CLOSED
  supervisor alarm: none; operator stop: no
  valve closed -> tank level becomes 4
Step 2: true level 4; sensor (COMPROMISED) reports 4
  controller sees 4 and commands valve CLOSED
  supervisor alarm: none; operator stop: no
  valve closed -> tank level becomes 3
Step 3: true level 3; sensor (COMPROMISED) reports 4
  controller sees 4 and commands valve CLOSED
  supervisor alarm: none; operator stop: no
  valve closed -> tank level becomes 2
Step 4: true level 2; sensor (COMPROMISED) reports 4
  controller sees 4 and commands valve CLOSED
  supervisor alarm: none; operator stop: no
  valve closed -> tank level becomes 1
Step 5: true level 1; sensor (COMPROMISED) reports 4
  controller sees 4 and commands valve CLOSED
  supervisor alarm: none; operator stop: no
  valve closed -> tank level becomes 0
```
