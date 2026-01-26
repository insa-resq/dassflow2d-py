from math import sqrt
from dassflow2d_py.resolution.ResolutionMethod import ResolutionMethod
from dassflow2d_py.d2dtime.TimeStepState import Node, TimeStepState
from dassflow2d_py.resolution.HLLCSolver import HLLCSolver

class EulerHLLC(ResolutionMethod):

    def __init__(self, hllc_solver: HLLCSolver, gravitational_constant: float):
        self.hllc_solver = hllc_solver
        self.g = gravitational_constant

    def balance_h(self, hL: float, hR: float, zL: float, zR: float) -> tuple[float, float]:
        """
        Well balance equations, modify hL and hR to transform them according to equation #13 in the original doc
        'https://github.com/DassHydro/dassflow2d/blob/master/doc/doc-dassflow2d-num.pdf'

        Args:
            hL (float): water height at the left cell
            hR (float): water height at the right cell
            zL (float): bathymetry at the left cell
            zR (float): bathymetry at the right cell

        Returns:
            tuple[float, float]: well balance versions of both hL and hR
        """
        well_balanced_hL = max(0.0, hL + zL - max(zL, zR))
        well_balanced_hR = max(0.0, hR + zR - max(zL, zR))
        return (well_balanced_hL, well_balanced_hR)

    def sp_term(self, h: float, wbh: float) -> tuple[float, float]:
        """
        Compute the Sp term in the resolution equations (Equation #15 of the original doc)
        'https://github.com/DassHydro/dassflow2 d/blob/master/doc/doc-dassflow2d-num.pdf'

        Args:
            h (float): current water height (at time n)
            wbh (float): well balanced version of the water height

        Returns:
            tuple[float, float]: Sp term (as a 2D vector)
        """
        return (0, (self.g/2) * (h**2 - wbh**2)) # missing * nK

    def correction(self, u, v, manning, delta ):

        corrected = [u.h , u.h * u.u * (2 * u.h**(2/3) / (u.h**(2/3) + sqrt(u.h**(4/3) + 4 * delta * 9.807**manning * manning**2 * delta**2 * abs(u.u))))]

        return Node(u.h, corrected[1], u.v) # u and v unchanged

    def resolve(self, previous_time_step, delta, mesh, bathymetry):
        """
        Implements a resolution method using euler time scheme and the hllc solver
        """
        return previous_time_step