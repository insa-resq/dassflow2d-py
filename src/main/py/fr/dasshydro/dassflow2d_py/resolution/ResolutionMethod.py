from enum import Enum

class TemporalScheme(Enum):
    EULER = "euler"
    SSP_RK2 = "ssp-rk2"
    IMEX = "imex"

class SpatialScheme(Enum):
    HLLC = "hllc"
    MUSCL = "muscl"
    LOW_FROUDE = "low-froude"

from abc import ABC, abstractmethod
from dassflow2d_py.d2dtime.TimeStepState import TimeStepState
from dassflow2d_py.mesh.Mesh import Mesh, Cell

from dassflow2d_py.resolution.EulerHLLC import EulerHLLC # TODO : Circular import

class ResolutionMethod(ABC):
    @abstractmethod
    def resolve(self, 
                previous_time_step: TimeStepState, 
                delta: float, 
                mesh: Mesh, 
                bathymetry: dict[Cell, float],
                manning: dict[Cell, tuple[float, float]]) -> TimeStepState:
                
        """
        Resolution call that should return a new (or modified) TimeStepState with corrected value

        Args:
            previous_time_step (TimeStepState): state at the time of call
            delta (float): time to skip to
            mesh (Mesh): geometry of the problem
            bathymetry (dict[Cell, float]): bathymetry of each cell (including ghost cells)

        Returns:
            TimeStepState: state after delta
        """

        solver = EulerHLLC()

        # TimeStepState = u, h, v

        edge_flux = {}

        edges = mesh.getEdges()
        cells = mesh.getCells()

        for edge in edges:
            cell0, cell1 = edge.getCells() # left and right cells

            u0 = previous_time_step.getNode(cell0)
            u1 = previous_time_step.getNode(cell1)
      
            h0_star, h1_star  = solver.balance_h(u0.h, u1.h, bathymetry[cell0], bathymetry[cell1])
   
            u0_star =  [h0_star, h0_star * u0.u, h0_star * u0.v]
            u1_star =  [h1_star, h1_star * u1.u, h1_star * u1.v]
 
            Sp = solver.sp_term(u0.h, h0_star)
            nx, ny = edge.getNormalVector() # normal

            # TODO : Verify matrix rotation
            
            flux_local = solver.hllc_solver.solve(u0_star, u1_star, (nx, ny))
            
            flux_post_rotation = None

            Sp = solver.sp_term(u0.h, h0_star)
            
            id = edge.getID()
            edge_flux[id] = edge.getLength() * flux_post_rotation + Sp

        next_time_step = {}
        
        for cell in cells:
            
            cell_edges = cell.getEdges()
            flux_sum = (0.0, 0.0)

            for edge in cell_edges:
                flux_sum += edge_flux[edge.getID()]
            permeter = cell.getPerimeter()

            uncorrected_time_step = previous_time_step.getNode(cell) - (delta / permeter) * flux_sum
            corrected_time_step = solver.correction(uncorrected_time_step, manning, delta)

            next_time_step[cell] = corrected_time_step

            # Data from patch manning
            # Separate with the h part - obliterated throughout
            # alpha and beta - for each cell

        return next_time_step


            