import unittest
from config import DEFAULT, with_changes
from simulation.actions import Action, ActionExecutor
from world.world_state import WorldState
class WorldStateTests(unittest.TestCase):
    def setUp(self):
        self.world = WorldState(DEFAULT)
    def test_starting_values_match_config(self):
        self.assertEqual(self.world.resources["food"], DEFAULT.start_food)
        self.assertEqual(self.world.population, 8)
        self.assertEqual(self.world.housing_capacity(), 8)
    def test_add_respects_storage_capacity(self):
        stored = self.world.add("food", 1000)
        self.assertEqual(self.world.resources["food"], DEFAULT.base_storage)
        self.assertEqual(stored, DEFAULT.base_storage - DEFAULT.start_food)
    def test_spend_refuses_when_unaffordable(self):
        with self.assertRaises(ValueError):
            self.world.spend({"wood": 999, "stone": 0})
        self.assertEqual(self.world.resources["wood"], DEFAULT.start_wood)  # unchanged
class ExecutorTests(unittest.TestCase):
    def setUp(self):
        self.world = WorldState(DEFAULT)
        self.ex = ActionExecutor(self.world)
    def test_unknown_action_is_rejected_not_crashed(self):
        res = self.ex.execute("Farmer", Action("destroy_world"))
        self.assertFalse(res.ok)
    def test_farm_food_adds_expected_amount(self):
        self.ex.execute("Farmer", Action("farm_food"))
        self.assertEqual(self.world.resources["food"], 20 + 9)   # 6 base + 3 farm
    def test_drought_halves_harvest(self):
        self.world.drought_today = True
        self.ex.execute("Farmer", Action("farm_food"))
        self.assertEqual(self.world.resources["food"], 20 + 4)   # int(9 * 0.5)
    def test_build_needs_materials(self):
        poor = WorldState(with_changes(DEFAULT, start_wood=0))
        res = ActionExecutor(poor).execute("Builder", Action("start_build", {"type": "house"}))
        self.assertFalse(res.ok)
        self.assertIsNone(poor.project)
    def test_build_lifecycle(self):
        self.ex.execute("Builder", Action("start_build", {"type": "farm"}))
        self.assertEqual(self.world.resources["wood"], 20 - 10)
        self.ex.execute("Builder", Action("work_build"))
        self.assertEqual(self.world.buildings["farm"], 1)         # not done yet
        self.ex.execute("Builder", Action("work_build"))
        self.assertEqual(self.world.buildings["farm"], 2)         # done
        self.assertIsNone(self.world.project)
    def test_cannot_start_two_projects(self):
        self.ex.execute("Builder", Action("start_build", {"type": "farm"}))
        res = self.ex.execute("Builder", Action("start_build", {"type": "farm"}))
        self.assertFalse(res.ok)
    def test_bad_building_type_is_rejected(self):
        res = self.ex.execute("Builder", Action("start_build", {"type": "castle"}))
        self.assertFalse(res.ok)
if __name__ == "__main__":
    unittest.main()