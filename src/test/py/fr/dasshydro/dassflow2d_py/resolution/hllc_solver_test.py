import unittest
import math

from dassflow2d_py.d2dtime.TimeStepState import Node
from dassflow2d_py.resolution.HLLCSolver import HLLCSolver


class TestHLLCSolver(unittest.TestCase):
    def setUp(self):
        self.g = 9.81
        self.solver = HLLCSolver(self.g)

    def test_water_at_rest(self):
        # Water at rest, same height on both sides
        h = 1.0
        u = 0.0
        v = 0.0
        left = Node(h, u, v)
        right = Node(h, u, v)
        fluxx, fluxy, fluxz = self.solver.solve(left, right)
        self.assertAlmostEqual(fluxx, 0.0, places=6)
        self.assertAlmostEqual(fluxy, 0.5 * self.g * h**2, places=6)
        self.assertAlmostEqual(fluxz, 0.0, places=6)

    def test_small_step(self):
        # Small step in height, zero velocity
        hL = 1.0
        hR = 1.1
        u = 0.0
        v = 0.0
        left = Node(hL, u, v)
        right = Node(hR, u, v)
        fluxx, fluxy, fluxz = self.solver.solve(left, right)
        # Check that fluxx is not zero (mass flux due to height difference)
        self.assertNotAlmostEqual(fluxx, 0.0, places=6)
        # Check that fluxz is zero (no transverse velocity)
        self.assertAlmostEqual(fluxz, 0.0, places=6)

    def test_non_zero_velocity(self):
        # Non-zero velocity, same height
        h = 1.0
        uL = 1.0
        uR = 1.0
        vL = 0.5
        vR = 0.5
        left = Node(h, uL, vL)
        right = Node(h, uR, vR)
        fluxx, _, fluxz = self.solver.solve(left, right)
        self.assertAlmostEqual(fluxx, h * uL, places=6)
        self.assertAlmostEqual(fluxz, fluxx * vL, places=6)

if __name__ == '__main__':
    unittest.main()