import unittest

from mascheck import Config, check

SENSOR = frozenset({"sensor"})
CONTROLLER = frozenset({"controller"})
SUPERVISOR = frozenset({"supervisor"})


class NormalOperation(unittest.TestCase):
    def test_all_properties_hold_without_attack(self):
        for prop in ("P1", "P2", "P3"):
            self.assertTrue(check(Config(), prop).holds, prop)


class Attacks(unittest.TestCase):
    def test_sensor_spoofing_causes_silent_overflow(self):
        result = check(Config(compromised=SENSOR), "P2")
        self.assertFalse(result.holds)
        self.assertFalse(any(step.alarm for step in result.pathway))

    def test_controller_attack_overflows_despite_alarm(self):
        p1 = check(Config(compromised=CONTROLLER), "P1")
        p2 = check(Config(compromised=CONTROLLER), "P2")
        self.assertFalse(p1.holds)
        self.assertTrue(p2.holds)  # the alarm fires, but the operator is too slow

    def test_supervisor_alone_causes_no_physical_harm(self):
        for prop in ("P1", "P3"):
            self.assertTrue(check(Config(compromised=SUPERVISOR), prop).holds, prop)


class Mitigations(unittest.TestCase):
    def test_interlock_blocks_overflow_from_any_single_agent(self):
        for attack in (SENSOR, CONTROLLER, SUPERVISOR):
            self.assertTrue(check(Config(compromised=attack, interlock=True), "P1").holds, attack)

    def test_interlock_does_not_prevent_loss_of_supply(self):
        self.assertFalse(check(Config(compromised=SENSOR, interlock=True), "P3").holds)

    def test_high_and_low_interlocks_protect_against_every_attack(self):
        everyone = frozenset({"sensor", "controller", "supervisor"})
        cfg = Config(compromised=everyone, interlock=True, low_interlock=True)
        for prop in ("P1", "P3"):
            self.assertTrue(check(cfg, prop).holds, prop)

    def test_shortest_pathway_is_returned(self):
        result = check(Config(compromised=CONTROLLER), "P1")
        self.assertEqual(result.steps_to_harm, 5)


if __name__ == "__main__":
    unittest.main()
