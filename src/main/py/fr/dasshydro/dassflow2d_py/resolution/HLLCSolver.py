import math

from dassflow2d_py.d2dtime.TimeStepState import Node


class HLLCSolver:

    def __init__(self, g: float):
        self.g = g

    def solve(self, left_node_value: Node, right_node_value: Node) -> tuple[float, float, float]:
        """
        solve flux equations for a couple of two nodes

        Args:
            left_node_value (Node): node of the left cell
            right_node_value (Node): node of the right cell

        Returns:
            tuple[float, float, float]: 3D flux vector
        """
        hL, uL, vL = left_node_value
        hR, uR, vR = right_node_value
        g = self.g

        cL  =  math.sqrt( g * hL )
        cR  =  math.sqrt( g * hR )

        sL  =  min(0.0, uL - cL, uR - 2.0 * cR + cL)
        sR  =  max(0.0, uR + cR, uL + 2.0 * cL - cR)

        #===================================================================================================================!
        #   Left and Right flux computation
        #===================================================================================================================!

        fLx  =  hL * uL
        fLy  =  hL * uL * uL  +  0.5 * g * hL * hL


        fRx  =  hR * uR
        fRy  =  hR * uR * uR  +  0.5 * g * hR * hR

        #===================================================================================================================!
        #   hll flux computation
        #===================================================================================================================!

        fluxx  =  sR * fLx - sL * fRx + sL * sR * (hR - hL)
        fluxy  =  sR * fLy - sL * fRy + sL * sR * (fRx - fLx)

        fluxx /= (sR - sL)
        fluxy /= (sR - sL)

        #===================================================================================================================!
        #   hllC flux computation
        #===================================================================================================================!

        sM  =  ( sL * hR * uR - sR * hL * uL - sL * sR * ( hR - hL ) ) / ( hR * ( uR - sR ) - hL * ( uL - sL ) )

        if sM < 0.0:

            fluxz  =  fluxx * vR

        elif sM > 0.0:

            fluxz  =  fluxx * vL

        else:

            fluxz  =  fluxx * (1/2) * ( vL + vR )
        
        return (fluxx, fluxy, fluxz)
