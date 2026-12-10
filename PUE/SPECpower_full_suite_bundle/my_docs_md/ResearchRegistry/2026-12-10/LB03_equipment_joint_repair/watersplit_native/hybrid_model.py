"""Hybrid (air + water) data center cooling model.
"""

import numpy as np


def cop_water_chiller(load_fraction, condenser_temp_c):
    cop = (
        20
        + 0.008840 * condenser_temp_c**2
        - 8.528931 * load_fraction**2
        + 9.885294 * load_fraction
        - 0.760621 * condenser_temp_c
        + 0.084615 * load_fraction * condenser_temp_c
    )
    return max(cop, 1.5)  # clamp to a physically plausible floor


def cop_air_chiller(load_fraction, condenser_temp_c):
    cop = (
        2.5
        + 0.002 * condenser_temp_c**2
        - 4.5 * load_fraction**2
        + 3.5 * load_fraction
        - 0.15 * condenser_temp_c
        + 0.1 * load_fraction * condenser_temp_c
    )
    return max(cop, 1.5)


def fan_power_kw(mass_flow_rate, air_density_kgm3, fan_pressure_pa, fan_efficiency):
    return mass_flow_rate / air_density_kgm3 * fan_pressure_pa / fan_efficiency / 1000


def air_density_kgm3(p_atm_pa, temp_c):
    """Ideal-gas air density (kg/m^3) at the given pressure and temperature."""
    return 1.293 * (p_atm_pa / 101325) * (273.15 / (273.15 + temp_c))


def pump_power_kw(mass_flow_rate, pump_pressure_pa, pump_efficiency, liquid_density):
    """Electrical pump power (kW) for a given liquid mass flow rate (kg/s)."""
    return pump_pressure_pa * mass_flow_rate / (1000 * pump_efficiency * liquid_density)


def air_cooled_chiller_power(cooling_load_kw, wet_bulb_temp_c, delta_air_c, load_fraction):
    """Total electrical power (kW) of the air-cooled (DX) chiller path:
    compressor + condenser water pump + CRAC supply fan.
    """
    cop_derate = -0.11  # empirical de-rating applied to the fitted COP curve
    cop = cop_air_chiller(load_fraction, wet_bulb_temp_c + 10) * (1 + cop_derate)
    chiller_power_kw = cooling_load_kw / cop

    heat_transfer_eff = 0.9
    delta_water_c = delta_air_c / heat_transfer_eff
    m_condenser_water = cooling_load_kw / (4.2 * delta_water_c)  # kg/s
    condenser_pump_pressure_pa, condenser_pump_eff = 143658, 0.7
    condenser_pump_power_kw = pump_power_kw(
        m_condenser_water, condenser_pump_pressure_pa, condenser_pump_eff, 1000
    )

    supply_air_density = 1.2  # kg/m^3, fixed CRAC supply-air density
    m_supply_air = cooling_load_kw / (1.01 * delta_air_c)
    crac_fan_pressure_pa, crac_fan_eff = 500, 0.8
    crac_fan_power_kw = fan_power_kw(
        m_supply_air, supply_air_density, crac_fan_pressure_pa, crac_fan_eff
    )

    return chiller_power_kw + crac_fan_power_kw + condenser_pump_power_kw


def get_wue(wet_bulb_temp_c, methodology: int = 1):

    slope_sat_curve = 3  # slope of the saturation curve at 20 C
    wet_bulb_temp_f = wet_bulb_temp_c * 9 / 5 + 32  # Celsius to Fahrenheit
    if methodology == 1:
        wue = (
            slope_sat_curve
            / (slope_sat_curve - 1)
            * (6e-5 * wet_bulb_temp_f**3 - 0.01 * wet_bulb_temp_f**2 + 0.61 * wet_bulb_temp_f - 10.4)
        )
    elif methodology == 2:
        wue = 1.3 * (-0.0001896 * wet_bulb_temp_f**2 + 0.03095 * wet_bulb_temp_f + 0.4442)
    else:
        raise ValueError(f"Unknown WUE methodology: {methodology}")
    return np.clip(wue, 0.05, None)


def water_cooled_chiller_power(
    cooling_load_kw, wet_bulb_temp_c, ct_approach_c, delta_air_c, load_fraction, methodology: int = 1
):

    cop_derate = -0.11
    condenser_temp_c = wet_bulb_temp_c + ct_approach_c
    cop = cop_water_chiller(load_fraction, condenser_temp_c) * (1 + cop_derate)
    chiller_power_kw = cooling_load_kw / cop

    # Chiller (condenser water) pump
    heat_transfer_eff = 0.9
    delta_water_c = delta_air_c / heat_transfer_eff
    m_condenser_water = cooling_load_kw / (4.2 * delta_water_c)  # kg/s
    chw_pump_pressure_pa, chw_pump_eff = 143658, 0.7
    chw_pump_power_kw = pump_power_kw(m_condenser_water, chw_pump_pressure_pa, chw_pump_eff, 1000)

    # Cooling tower rejects both the cooling load and the chiller's own heat of compression
    ct_heat_rejected_kw = cooling_load_kw + chiller_power_kw
    delta_ct_c = 5  # cooling tower range, deg C
    m_ct_water = ct_heat_rejected_kw / (4.2 * delta_ct_c)
    ct_pump_pressure_pa, ct_pump_eff = 208660, 0.7
    ct_pump_power_kw = pump_power_kw(m_ct_water, ct_pump_pressure_pa, ct_pump_eff, 1000)

    wue_static = get_wue(wet_bulb_temp_c, methodology)  # L/kWh
    evaporation_l_per_h = wue_static * ct_heat_rejected_kw

    lg_ratio = 4  # cooling tower liquid-to-gas mass flow ratio
    m_ct_air = ct_heat_rejected_kw / lg_ratio / 3600
    outdoor_air_density = air_density_kgm3(101325, wet_bulb_temp_c)
    ct_fan_pressure_pa, ct_fan_eff = 500, 0.8
    ct_fan_power_kw = fan_power_kw(m_ct_air, outdoor_air_density, ct_fan_pressure_pa, ct_fan_eff)

    total_power_kw = chiller_power_kw + chw_pump_power_kw + ct_pump_power_kw + ct_fan_power_kw
    return evaporation_l_per_h, total_power_kw


def main_hybrid(wet_bulb_temperature, percentage_water, Power_IT, methodology: int = 1):

    percentage_air = 1 - percentage_water

    # Facility overheads on top of IT power
    ups_eff = 0.95
    pdu_loss_rate = 0.02
    lighting_fraction = 0.02
    sensible_heat_ratio = 0.99

    ups_loss_kw = Power_IT / ups_eff - Power_IT
    pdu_loss_kw = Power_IT / (1 - pdu_loss_rate) - Power_IT
    lighting_kw = Power_IT * lighting_fraction

    total_heat_kw = Power_IT + ups_loss_kw + pdu_loss_kw + lighting_kw
    cooling_req = total_heat_kw + total_heat_kw * ((1 - sensible_heat_ratio) / sensible_heat_ratio)
    assert cooling_req >= 0, "Cooling requirement must be non-negative"

    # CRAC supply fan power (shared by both cooling paths)
    supply_air_temp_c = 16
    delta_air = 5
    supply_air_density = air_density_kgm3(101325, supply_air_temp_c)
    m_supply_air = cooling_req / (1.01 * delta_air)
    crac_fan_pressure_pa, crac_fan_eff = 500, 0.8
    crac_fan_power_kw = fan_power_kw(m_supply_air, supply_air_density, crac_fan_pressure_pa, crac_fan_eff)

    ct_approach_c = 3  # cooling tower approach temperature

    q_water = cooling_req * percentage_water
    q_air = cooling_req * percentage_air

    evaporation_l_per_h, water_path_power_kw = water_cooled_chiller_power(
        q_water, wet_bulb_temperature, ct_approach_c, delta_air, percentage_water, methodology
    )
    air_path_power_kw = air_cooled_chiller_power(q_air, wet_bulb_temperature, delta_air, percentage_air)

    WUE = evaporation_l_per_h / Power_IT

    power_components_kw = np.array(
        [Power_IT, ups_loss_kw, pdu_loss_kw, lighting_kw, water_path_power_kw, air_path_power_kw, crac_fan_power_kw]
    )
    PUE = np.sum(power_components_kw) / Power_IT

    return PUE, WUE


if __name__ == "__main__":
    # Quick sanity check: fully air-cooled system (percentage_water = 0)
    # at a 30C wet-bulb temperature, 1 kW of IT load.
    PUE, WUE = main_hybrid(wet_bulb_temperature=30, percentage_water=0, Power_IT=1, methodology=1)
    print(f"PUE: {PUE:.3f}")
    print(f"WUE: {WUE:.3f} L/kWh")
