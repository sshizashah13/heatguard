"""Outdoor WBGT for hourly Open-Meteo data, using Liljegren et al. (2008).

WBGT = 0.7 Tnwb + 0.2 Tg + 0.1 T  (ISO 7243, outdoors in sun), with the natural
wet-bulb (Tnwb) and globe (Tg) temperatures from scripts/liljegren.py.
Open-Meteo radiation is the mean of the preceding hour, so the sun position is
taken at the middle of that hour (avg=60).
"""
import pandas as pd

try:
    from scripts.liljegren import calc_wbgt
except ImportError:
    from liljegren import calc_wbgt

KARACHI = (24.8607, 67.0011)
PK_UTC_OFFSET = 5        # Pakistan Standard Time, no daylight saving
DEFAULT_PRESSURE = 1005.0


def add_wbgt_to_df(df, lat=KARACHI[0], lon=KARACHI[1], gmt=PK_UTC_OFFSET, urban=1):
    """Adds wet_bulb_c (psychrometric), nat_wet_bulb_c, globe_temp_c and WBGT."""
    df = df.copy()
    t = pd.to_datetime(df['time'])
    pres = df['pressure_hpa'] if 'pressure_hpa' in df else pd.Series(DEFAULT_PRESSURE, index=df.index)
    out = []
    for ts, temp, rh, u, sw, p in zip(t, df['temp_c'], df['rh_pct'], df['wind_ms'], df['solar_wm2'], pres):
        if pd.isna(p):
            p = DEFAULT_PRESSURE
        r = calc_wbgt(ts.year, ts.month, ts.day, ts.hour, ts.minute, gmt, 60, lat, lon,
                      max(float(sw), 0.0), float(p), float(temp), max(float(rh), 1.0), float(u),
                      zspeed=10.0, dt=-1.0, urban=urban)
        out.append((r['Tpsy'], r['Tnwb'], r['Tg'], r['WBGT']))
    df['wet_bulb_c'], df['nat_wet_bulb_c'], df['globe_temp_c'], df['WBGT'] = zip(*out)
    return df


if __name__ == '__main__':
    df = pd.read_csv('data/karachi_2015_heatwave.csv')
    df = add_wbgt_to_df(df)
    print(df[['time', 'temp_c', 'rh_pct', 'globe_temp_c', 'nat_wet_bulb_c', 'WBGT']].head(10))
    print(f"\nMax WBGT: {df['WBGT'].max():.2f} °C at {df.loc[df['WBGT'].idxmax(), 'time']}")
    df.to_csv('data/karachi_2015_with_wbgt.csv', index=False)
