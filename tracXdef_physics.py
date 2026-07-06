"""
AxisDef's - TracXdef Physics Module

2D Trajectory Analysis and Mapping Simulator 

Components:
1) Variable Gravitational Acceleration
2) International Standard Atmosphere approximation
3) Pressure-Adjusted Thrust Calculation Model
4) Mach-dependent Drag Coefficient Model
"""

from math import *

"""CONSTANTS"""
Re = 63_71_000  # Radius of Earth in meters
g0 = 9.80665 # Standard Aerospace Gravity in m/s^2
p_sea = 1_01_325  # Sea Level Pressure in Pascals



"""Calculates dynamic Gravitational Acceleration using the Inverse Square Law."""
def calc_dynamic_gravity(altitude):
    
    return g0 * (Re / (Re + altitude))**2



"""Calculates the atmospheric density and pressure based 
on altitude using the International Standard Atmosphere model."""
def calc_atmosphere(altitude):
    
    if altitude < 11_000:
        
        rho = 1.225 * (1 - 0.0000225577 * altitude)**4.25588
        
        p = 1_01_325 * (1 - 0.0000225577 * altitude)**5.25588
    
    
    elif altitude < 50_000:
        
        rho = 0.3639 * exp(-0.000157 * (altitude - 11_000))
        
        p = 22_632 * exp(-0.000157 * (altitude - 11_000))
    
    
    else:
        
        rho = 0.001 * exp(-0.00016 * (altitude - 50000))
        
        p = 0.01 
    
    return max(rho, 1e-9), max(p, 0.0)



"""Calculates the thrust of an engine based on sea level thrust model"""
def calc_thrust(sea_level_thrust, pressure, nozzle_exit_area):
    
    raw_thrust = sea_level_thrust + (p_sea - pressure) * nozzle_exit_area
    
    return min(raw_thrust, sea_level_thrust * 1.3)




"""Calculates the dynamic drag coefficient based on Mach number and altitude."""
def calc_dynamic_dc(velocity_magnitude, altitude, base_drag_coeff):
    
    
    temp = 288.15 - (0.0065 * altitude) if altitude < 11_000 else 216.65
    
    a = sqrt(1.4 * 287 * temp)
    
    mach = velocity_magnitude / a

    if mach < 0.8: return base_drag_coeff
    
    elif 0.8 <= mach <= 1.2: return base_drag_coeff + (mach - 0.8) * 2.5
    
    elif 1.2 < mach < 10.0: return max(0.40, 0.70 - (mach - 1.2) * 0.05)
    
    else: return 0.62 

#end of the file - designed and written by - @satvik-7773 (GitHub) - 2026   