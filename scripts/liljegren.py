"""Outdoor WBGT from standard weather data (Liljegren et al., 2008).

Python port of James Liljegren's C code (Argonne National Laboratory), as
distributed in the pywbgt package (src/pywbgt/src/liljegren_c.c). Function and
constant names follow the C code. tests/test_liljegren.py checks this port
against the compiled C code.

Liljegren, J.C., Carhart, R.A., Lawday, P., Tschopp, S., Sharp, R. (2008).
Modeling the wet bulb globe temperature using standard meteorological
measurements. J. Occup. Environ. Hyg. 5(10), 645-655.
"""
import math

SOLAR_CONST = 1367.0
STEFANB = 5.6696e-8
CP = 1003.5
M_AIR = 28.97
M_H2O = 18.015
RATIO = CP * M_AIR / M_H2O
R_GAS = 8314.34
R_AIR = R_GAS / M_AIR
PR = CP / (CP + 1.25 * R_AIR)

EMIS_WICK, ALB_WICK, D_WICK, L_WICK = 0.95, 0.4, 0.007, 0.0254
EMIS_GLOBE, ALB_GLOBE, D_GLOBE = 0.95, 0.05, 0.0508
EMIS_SFC, ALB_SFC = 0.999, 0.45
CZA_MIN = 0.00873
NORMSOLAR_MAX = 0.85
REF_HEIGHT = 2.0
MIN_SPEED = 0.13
CONVERGENCE = 0.02
MAX_ITER = 50

DEG_RAD = math.pi / 180.0
RAD_DEG = 180.0 / math.pi
TWOPI = 2.0 * math.pi


def daynum(year, month, day):
    begmonth = [0, 0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
    d = begmonth[month] + day
    if leap and month > 2:
        d += 1
    return d


def dew_point(e):
    z = math.log(e / (6.1121 * 1.004))
    return 273.15 + 240.97 * z / (17.502 - z)


def esat(tk):
    y = (tk - 273.15) / (tk - 32.18)
    return 1.004 * 6.1121 * math.exp(17.502 * y)


def emis_atm(tair, rh):
    return 0.575 * (rh * esat(tair)) ** 0.143


def evap(tair):
    return (313.15 - tair) / 30.0 * (-71100.0) + 2.4073e6


def est_wind_speed(speed, zspeed, stability_class, urban, min_speed):
    urban_exp = [0.15, 0.15, 0.20, 0.25, 0.30, 0.30]
    rural_exp = [0.07, 0.07, 0.10, 0.15, 0.35, 0.55]
    exponent = (urban_exp if urban else rural_exp)[stability_class - 1]
    return max(speed * (REF_HEIGHT / zspeed) ** exponent, min_speed)


def diffusivity(tair, pair):
    pcrit13 = (36.4 * 218.0) ** (1.0 / 3.0)
    tcrit512 = (132.0 * 647.3) ** (5.0 / 12.0)
    tcrit12 = math.sqrt(132.0 * 647.3)
    mmix = math.sqrt(1.0 / M_AIR + 1.0 / M_H2O)
    patm = pair / 1013.25
    return 3.640e-4 * (tair / tcrit12) ** 2.334 * pcrit13 * tcrit512 * mmix / patm * 1e-4


def viscosity(tair):
    tr = tair / 97.0
    omega = (tr - 2.9) / 0.4 * (-0.034) + 1.048
    return 2.6693e-6 * math.sqrt(M_AIR * tair) / (3.617 * 3.617 * omega)


def thermal_cond(tair):
    return (CP + 1.25 * R_AIR) * viscosity(tair)


def h_sphere_in_air(diameter, tair, pair, speed):
    density = pair * 100.0 / (R_AIR * tair)
    re = speed * density * diameter / viscosity(tair)
    nu = 2.0 + 0.6 * math.sqrt(re) * PR ** 0.3333
    return nu * thermal_cond(tair) / diameter


def h_cylinder_in_air(diameter, tair, pair, speed):
    density = pair * 100.0 / (R_AIR * tair)
    re = speed * density * diameter / viscosity(tair)
    nu = 0.281 * re ** (1.0 - 0.4) * PR ** (1.0 - 0.56)
    return nu * thermal_cond(tair) / diameter


def solarposition(year, month, day, latitude, longitude):
    """Solar altitude (deg, refraction-corrected) and Earth-Sun distance (AU)."""
    daynumber = daynum(year, month, int(day))
    delta_years = year - 2000
    delta_days = delta_years * 365 + int(delta_years / 4) + daynumber
    if year > 2000:
        delta_days += 1
    days_j2000 = delta_days - 1.5
    cent_j2000 = days_j2000 / 36525.0
    ut = math.modf(day)[0]
    days_j2000 += ut
    ut *= 24.0

    mean_anomaly = math.modf((357.528 + 0.9856003 * days_j2000) / 360.0)[0] * TWOPI
    mean_longitude = math.modf((280.460 + 0.9856474 * days_j2000) / 360.0)[0] * TWOPI
    mean_obliquity = (23.439 - 4.0e-7 * days_j2000) * DEG_RAD
    ecliptic_long = ((1.915 * math.sin(mean_anomaly)) + (0.020 * math.sin(2.0 * mean_anomaly))) * DEG_RAD + mean_longitude
    distance = 1.00014 - 0.01671 * math.cos(mean_anomaly) - 0.00014 * math.cos(2.0 * mean_anomaly)

    ap_ra = math.atan2(math.cos(mean_obliquity) * math.sin(ecliptic_long), math.cos(ecliptic_long))
    if ap_ra < 0.0:
        ap_ra += TWOPI
    ap_ra = math.modf(ap_ra / TWOPI)[0] * 24.0
    ap_dec = math.asin(math.sin(mean_obliquity) * math.sin(ecliptic_long))

    gmst0h = 24110.54841 + cent_j2000 * (8640184.812866 + cent_j2000 * (0.093104 - cent_j2000 * 6.2e-6))
    gmst0h = math.modf(gmst0h / 3600.0 / 24.0)[0] * 24.0
    if gmst0h < 0.0:
        gmst0h += 24.0
    lmst = gmst0h + (ut * 1.00273790934) + longitude / 15.0
    lmst = math.modf(lmst / 24.0)[0] * 24.0
    if lmst < 0.0:
        lmst += 24.0

    local_ha = lmst - ap_ra
    if local_ha < -12.0:
        local_ha += 24.0
    elif local_ha > 12.0:
        local_ha -= 24.0
    lat = latitude * DEG_RAD
    local_ha = local_ha / 24.0 * TWOPI
    altitude = math.asin(math.sin(ap_dec) * math.sin(lat) + math.cos(ap_dec) * math.cos(local_ha) * math.cos(lat))
    tan_alt = math.tan(altitude) if abs(altitude) < 1.57079615 else 6.0e6
    altitude *= RAD_DEG

    pressure, temp = 1013.25, 15.0
    if altitude < -1.0 or tan_alt == 6.0e6:
        refraction = 0.0
    elif altitude < 19.225:
        refraction = (0.1594 + altitude * (0.0196 + 0.00002 * altitude)) * pressure
        refraction /= (1.0 + altitude * (0.505 + 0.0845 * altitude)) * (273.0 + temp)
    else:
        refraction = 0.00452 * (pressure / (273.0 + temp)) / tan_alt
    return altitude + refraction, distance


def calc_solar_parameters(year, month, day, lat, lon, solar):
    elev, soldist = solarposition(year, month, day, lat, lon)
    cza = math.cos((90.0 - elev) * DEG_RAD)
    toasolar = SOLAR_CONST * max(0.0, cza) / (soldist * soldist)
    if cza < CZA_MIN:
        toasolar = 0.0
    if toasolar > 0.0:
        normsolar = min(solar / toasolar, NORMSOLAR_MAX)
        solar = normsolar * toasolar
        if normsolar > 0.0:
            fdir = math.exp(3.0 - 1.34 * normsolar - 1.65 / normsolar)
            fdir = max(min(fdir, 0.9), 0.0)
        else:
            fdir = 0.0
    else:
        solar, fdir = 0.0, 0.0
    return solar, cza, fdir


def stab_srdt(daytime, speed, solar, dt):
    lsrdt = [[1, 1, 2, 4, 0, 5, 6, 0],
             [1, 2, 3, 4, 0, 5, 6, 0],
             [2, 2, 3, 4, 0, 4, 4, 0],
             [3, 3, 4, 4, 0, 0, 0, 0],
             [3, 4, 4, 4, 0, 0, 0, 0],
             [0, 0, 0, 0, 0, 0, 0, 0]]
    if daytime:
        j = 0 if solar >= 925.0 else 1 if solar >= 675.0 else 2 if solar >= 175.0 else 3
        i = 4 if speed >= 6.0 else 3 if speed >= 5.0 else 2 if speed >= 3.0 else 1 if speed >= 2.0 else 0
    else:
        j = 6 if dt >= 0.0 else 5
        i = 2 if speed >= 2.5 else 1 if speed >= 2.0 else 0
    return lsrdt[i][j]


def twb(tair, rh, pair, speed, solar, fdir, cza, rad):
    """Natural (rad=1) or psychrometric (rad=0) wet-bulb temperature, degC."""
    tsfc = tair
    sza = math.acos(cza)
    eair = rh * esat(tair)
    twb_prev = dew_point(eair)
    heat = 0.0
    for _ in range(MAX_ITER):
        tref = 0.5 * (twb_prev + tair)
        if rad == 1:
            fatm = (STEFANB * EMIS_WICK * (0.5 * (emis_atm(tair, rh) * tair ** 4 + EMIS_SFC * tsfc ** 4) - twb_prev ** 4)
                    + (1.0 - ALB_WICK) * solar * ((1.0 - fdir) * (1.0 + 0.25 * D_WICK / L_WICK)
                                                  + fdir * ((math.tan(sza) / math.pi) + 0.25 * D_WICK / L_WICK) + ALB_SFC))
            heat = fatm / h_cylinder_in_air(D_WICK, tref, pair, speed)
        ewick = esat(twb_prev)
        density = pair * 100.0 / (R_AIR * tref)
        sc = viscosity(tref) / (density * diffusivity(tref, pair))
        twb_new = tair - evap(tref) / RATIO * (ewick - eair) / (pair - ewick) * (PR / sc) ** 0.56 + heat
        if abs(twb_new - twb_prev) < CONVERGENCE:
            return twb_new - 273.15
        twb_prev = 0.9 * twb_prev + 0.1 * twb_new
    return float('nan')


def tglobe(tair, rh, pair, speed, solar, fdir, cza, d_globe=D_GLOBE):
    """Black globe temperature, degC."""
    tsfc = tair
    tg_prev = tair
    for _ in range(MAX_ITER):
        tref = 0.5 * (tg_prev + tair)
        h = h_sphere_in_air(d_globe, tref, pair, speed)
        tg_new = (0.5 * (emis_atm(tair, rh) * tair ** 4 + EMIS_SFC * tsfc ** 4)
                  - h / (STEFANB * EMIS_GLOBE) * (tg_prev - tair)
                  + solar / (2.0 * STEFANB * EMIS_GLOBE) * (1.0 - ALB_GLOBE) * (fdir * (1.0 / (2.0 * cza) - 1.0) + 1.0 + ALB_SFC)) ** 0.25
        if abs(tg_new - tg_prev) < CONVERGENCE:
            return tg_new - 273.15
        tg_prev = 0.9 * tg_prev + 0.1 * tg_new
    return float('nan')


def calc_wbgt(year, month, day, hour, minute, gmt, avg, lat, lon, solar, pres, tair_c, relhum, speed,
              zspeed=10.0, dt=-1.0, urban=1, min_speed=MIN_SPEED, d_globe=D_GLOBE):
    """Return dict with est_speed, solar_adj, Tg, Tnwb, Tpsy, WBGT (degC).

    hour/minute are local standard time; gmt is LST-GMT in hours (+5 for Pakistan);
    avg is the averaging period of the inputs in minutes, ending at hour:minute.
    """
    min_speed = max(min_speed, MIN_SPEED)
    hour_gmt = hour - gmt + (minute - 0.5 * avg) / 60.0
    dday = day + hour_gmt / 24.0
    solar, cza, fdir = calc_solar_parameters(year, month, dday, lat, lon, solar)
    if zspeed != REF_HEIGHT:
        stability_class = stab_srdt(cza > 0.0, speed, solar, dt)
        speed = est_wind_speed(speed, zspeed, stability_class, urban, min_speed)
    else:
        speed = max(speed, min_speed)
    tk = tair_c + 273.15
    rh = 0.01 * relhum
    tg = tglobe(tk, rh, pres, speed, solar, fdir, cza, d_globe)
    tnwb = twb(tk, rh, pres, speed, solar, fdir, cza, 1)
    tpsy = twb(tk, rh, pres, speed, solar, fdir, cza, 0)
    return {'est_speed': speed, 'solar_adj': solar, 'Tg': tg, 'Tnwb': tnwb, 'Tpsy': tpsy,
            'WBGT': 0.1 * tair_c + 0.2 * tg + 0.7 * tnwb}

