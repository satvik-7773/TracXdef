"""
AxisDef's - TracXdef Logic Module

2D Trajectory Analysis and Mapping Simulator 

Components:
1) Velocity and Position Derivative Calculation
2) Runge-Kutta 4th Order Integration Method
3) Mission Simulation and Parameter Management

"""
from math import *

import tracXdef_physics as phys

"""CONSTANTS"""
EARTH_SURFACE_SPEED = 463.0


"""Imports the required physics module and defines constants for the simulation, including Earth's surface speed."""
def get_derivatives(state, t, parameters):
    
    radius, theta, radial_velocity, tangential_velocity, object_mass = state
    
    altitude = radius - phys.Re
    
    if altitude < 0 and radial_velocity < 0: return ([0]*5, altitude, 0.0, 0.0, 0.0)
    
    rho, pressure = phys.calc_atmosphere(max(0, altitude))
    
    gravity_dynamic = phys.calc_dynamic_gravity(max(0, altitude))
    
    
    
    if t < parameters['burn_time'] and object_mass > (parameters['payload_mass'] + parameters['body_mass']):
        
        thrust = phys.calc_thrust(parameters['thrust_sea_level'], pressure, parameters['nozzle_exit_area'])
        
        mdot = -parameters['fuel_mass'] / parameters['burn_time']
    
    
    else:
        
        thrust = mdot = 0

    
    velocity_magnitude = sqrt(radial_velocity**2 + tangential_velocity**2)
    
    
    if velocity_magnitude > 0.1:
        
        drag = (0.5 * rho * velocity_magnitude**2 * phys.calc_dynamic_dc(velocity_magnitude,max(0, altitude),parameters["drag_coefficient"])* parameters["cross_sectional_area"])
        
        drag_radial = drag * (radial_velocity / velocity_magnitude)
        
        drag_tangential = drag * (tangential_velocity / velocity_magnitude)
    
    
    else:
        
        drag = 0.0
        drag_radial = 0.0
        drag_tangential = 0.0

   
    d_vr = (tangential_velocity**2 / radius) - gravity_dynamic + (thrust * sin(parameters['A_rad']) - drag_radial) / object_mass
    
    d_vt = (-radial_velocity * tangential_velocity / radius) + (thrust * cos(parameters['A_rad']) - drag_tangential) / object_mass

    
    return ([radial_velocity, tangential_velocity/radius, d_vr, d_vt, mdot],altitude,velocity_magnitude,thrust,drag)



"""Calculates the mission trajectory based on the provided parameters, using the Runge-Kutta method for numerical integration."""
def calculate_mission(A, T, Bt, Pm, Fm, Bm, Dc, dt, Ac, Ae):
    
    Re = phys.Re
    
    calibrated_ae = min(Ae, Ac * 0.6)
    
    parameters = {'A_rad': radians(A), 'thrust_sea_level': T, 'burn_time': Bt, 'fuel_mass': Fm, 
                'payload_mass': Pm, 'body_mass': Bm, 'drag_coefficient': Dc, 'nozzle_exit_area': calibrated_ae, 'cross_sectional_area': Ac,}
    
    
    
    state = [Re + 0.1, 0.0, 0.0, EARTH_SURFACE_SPEED * cos(radians(21.0)), Pm + Bm + Fm]
    
    t = 0

    telemetry = {"time": [],"altitude": [],"velocity": [],"downrange": [],"fuel_mass": [],"thrust": [],"drag": [],"mach": []}

    while t < 1.0 or state[0] >= Re:
        
        k1, altitude, velocity_magnitude, thrust, drag = get_derivatives(state, t, parameters)
        
        k2, _, _, _, _ = get_derivatives([state[i] + k1[i] * dt / 2 for i in range(5)],t + dt / 2,parameters)

        k3, _, _, _, _ = get_derivatives([state[i] + k2[i] * dt / 2 for i in range(5)],t + dt / 2,parameters)

        k4, _, _, _, _ = get_derivatives([state[i] + k3[i] * dt for i in range(5)],t + dt,parameters)
        
        
        for i in range(5):
            
            state[i] += (dt/6.0) * (k1[i] + 2*k2[i] + 2*k3[i] + k4[i])
        
        t += dt

        telemetry["time"].append(t)

        telemetry["altitude"].append(altitude)

        telemetry["velocity"].append(velocity_magnitude)

        telemetry["downrange"].append(Re * state[1])

        telemetry["fuel_mass"].append(max(0.0, state[4] - parameters["payload_mass"] - parameters["body_mass"]))

        telemetry["thrust"].append(thrust)

        telemetry["drag"].append(drag)

        temp = 288.15 - (0.0065 * altitude) if altitude < 11000 else 216.65

        speed_of_sound = sqrt(1.4 * 287 * temp)

        mach = velocity_magnitude / speed_of_sound

        telemetry["mach"].append(mach)
        


        
        
        if t > 5.0 and state[0] < Re: break
        
        if t > 15000: break

    
    
    return (Re * state[1], t, telemetry)

#end of the file - designed and written by - @satvik-7773 (GitHub) - 2026