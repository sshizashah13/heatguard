"""All numbers for the revised paper (reviewer comments 1-6).

python -m scripts.revision_analysis      (from the repo root)

Downloads (cached in data/):
  - Open-Meteo archive (ERA5), Karachi, every June 2010-2024
  - NOAA ISD hourly reports, Jinnah International Airport (WMO 41780), June 2014-2016
Writes documentation/revision_results.md and data/revision_*.csv.
"""
import json
import math
import os
import time

import numpy as np
import pandas as pd
import requests

from scripts.fetch_weather import fetch_weather
from scripts.wbgt_calculator import add_wbgt_to_df, KARACHI
from scripts import occupation_classifier as oc

YEARS = list(range(2010, 2025))
BASE_YEARS = [y for y in YEARS if y != 2015]
WIN = ('06-18', '06-25')                      # 18-25 June, 192 h
ISD_STATION = '41780099999'                   # Jinnah International, Karachi
ISD_URL = 'https://www.ncei.noaa.gov/access/services/data/v1'
OUT_MD = 'documentation/revision_results.md'
lines = []


def say(s=''):
    print(s)
    lines.append(s)


def june(year):
    f = f'data/karachi_june_{year}.csv'
    if not os.path.exists(f):
        fetch_weather(f'{year}-06-01', f'{year}-06-30', city='Karachi').to_csv(f, index=False)
        time.sleep(1)
    d = pd.read_csv(f, parse_dates=['time'])
    return add_wbgt_to_df(d)


def window(d, year):
    return d[(d['time'] >= f'{year}-{WIN[0]}') & (d['time'] < pd.Timestamp(f'{year}-{WIN[1]}') + pd.Timedelta(days=1))]


def longest_run(mask, times):
    best, cur, start, best_span = 0, 0, None, (None, None)
    for m, t in zip(mask, times):
        if m:
            cur += 1
            start = t if cur == 1 else start
            if cur > best:
                best, best_span = cur, (start, t)
        else:
            cur = 0
    return best, best_span


def station(year, hourly=True):
    f = f'data/opkc_isd_{year}.json'
    if not os.path.exists(f):
        r = requests.get(ISD_URL, params={'dataset': 'global-hourly', 'stations': ISD_STATION,
                                          'startDate': f'{year}-05-31', 'endDate': f'{year}-07-01', 'format': 'json'}, timeout=120)
        r.raise_for_status()
        open(f, 'w').write(r.text)
    rows = []
    for r in json.load(open(f)):
        t = pd.Timestamp(r['DATE']) + pd.Timedelta(hours=5)          # UTC -> PKT
        if hourly and 10 < t.minute < 50:
            continue
        tmp, tq = r.get('TMP', '+9999,9').split(',')[:2]
        dew, dq = r.get('DEW', '+9999,9').split(',')[:2]
        w = r.get('WND', '999,9,9,9999,9').split(',')
        if tmp == '+9999' or dew == '+9999' or tq not in '15' or dq not in '15':
            continue
        T, Td = int(tmp) / 10, int(dew) / 10
        rh = 100 * math.exp(17.625 * Td / (243.04 + Td)) / math.exp(17.625 * T / (243.04 + T))
        ws = int(w[3]) / 10 if w[3] != '9999' else np.nan
        ws = max(ws, 0.5) if ws == ws else ws          # 'calm' (0) means below 1 knot; use 0.5 m/s
        rows.append((t.round('h') if hourly else t, T, Td, rh, ws, r['REPORT_TYPE'].strip()))
    s = pd.DataFrame(rows, columns=['time', 'temp_c', 'dew_c', 'rh_pct', 'wind_ms', 'type'])
    if not hourly:
        return s[s['time'].dt.month == 6].reset_index(drop=True)
    s['pref'] = (s['type'] != 'FM-15').astype(int)                    # prefer METAR, then SYNOP
    s = s.sort_values(['time', 'pref']).drop_duplicates('time').drop(columns='pref')
    return s[(s['time'].dt.month == 6)].reset_index(drop=True)


def main():
    os.makedirs('documentation', exist_ok=True)
    D = {y: june(y) for y in YEARS}
    P = oc.OCCUPATION_PROFILES
    OUT = oc.OUTDOOR_PROFILES
    lim = {k: P[k]['limits']['extreme'] for k in P}

    w = window(D[2015], 2015).reset_index(drop=True)
    assert len(w) == 192
    pk = w['WBGT'].idxmax()
    say('# Revision results (Liljegren WBGT, NIOSH-derived tiers)')
    say()
    say('## 1. June 2015 heatwave, 18-25 June (192 h), ERA5 via Open-Meteo')
    say(f"WBGT range {w['WBGT'].min():.2f}-{w['WBGT'].max():.2f} °C; peak {w['WBGT'].max():.2f} °C at {w.loc[pk, 'time']:%d %b %H:%M}")
    r = w.loc[pk]
    say(f"Peak hour inputs: T {r.temp_c} °C, RH {r.rh_pct} %, wind10 {r.wind_ms} m/s, SW {r.solar_wm2} W/m2, "
        f"Tg {r.globe_temp_c:.1f}, Tnwb {r.nat_wet_bulb_c:.1f}, Tpsy {r.wet_bulb_c:.1f}")
    sun = w['solar_wm2'] > 300
    say(f"Tg - T: sunlit hours (SW>300) mean {(w.globe_temp_c - w.temp_c)[sun].mean():.1f}, min {(w.globe_temp_c - w.temp_c)[sun].min():.1f}; "
        f"night (SW=0) mean {(w.globe_temp_c - w.temp_c)[w.solar_wm2 == 0].mean():.1f}")
    say(f"Tnwb - Tpsy: sunlit mean {(w.nat_wet_bulb_c - w.wet_bulb_c)[sun].mean():.2f}, max {(w.nat_wet_bulb_c - w.wet_bulb_c).max():.2f}")
    day = w.groupby(w['time'].dt.date).agg(Tmax=('temp_c', 'max'), WBGTmax=('WBGT', 'max'))
    say('Daily maxima:')
    say(day.round(2).to_string())
    at_peak = [k for k in OUT if r.WBGT >= lim[k]]
    say(f"Outdoor profiles at EXTREME at the peak hour: {len(at_peak)} of {len(OUT)}; not EXTREME: {[k for k in OUT if k not in at_peak]}")
    say(f"Tier at peak by profile: { {k: oc.classify_risk(r.WBGT, k) for k in OUT} }")

    rows = []
    for k in P:
        m = w['WBGT'] >= lim[k]
        run, (a, b) = longest_run(m, w['time'])
        hi = (w['WBGT'] >= P[k]['limits']['high']).sum()
        rows.append(dict(profile=k, label=P[k]['label'], M=P[k]['metabolic_rate_W'], iso_class=oc.iso7243_class(P[k]['metabolic_rate_W']),
                         RAL=P[k]['thresholds']['moderate'], REL=P[k]['thresholds']['high'], EXT=P[k]['thresholds']['extreme'],
                         heat_source=P[k]['heat_source'], ext_h_2015=int(m.sum()), high_or_above_h_2015=int(hi),
                         run_h=run, run_start=a, run_end=b, rel_exceed_peak=oc.rel_exceedance(r.WBGT, k)))
    T15 = pd.DataFrame(rows)

    # 2. baseline years (comment 4)
    say()
    say('## 2. Same window (18-25 June) in 14 other years, 2010-2024 except 2015')
    for y in YEARS:
        wy = window(D[y], y)
        T15[f'ext_{y}'] = [int((wy['WBGT'] >= lim[k]).sum()) for k in T15.profile]
        T15[f'june_ext_{y}'] = [int((D[y]['WBGT'] >= lim[k]).sum()) for k in T15.profile]
    bcols = [f'ext_{y}' for y in BASE_YEARS]
    T15['base_mean'] = T15[bcols].mean(axis=1).round(1)
    T15['base_max'] = T15[bcols].max(axis=1)
    T15['base_years_any'] = (T15[bcols] > 0).sum(axis=1)
    T15['rank_2015'] = [1 + int((T15.loc[i, bcols] > T15.loc[i, 'ext_2015']).sum()) for i in T15.index]
    T15['base_year_max'] = [BASE_YEARS[int(np.argmax(T15.loc[i, bcols].values))] for i in T15.index]
    peaks = {y: round(window(D[y], y)['WBGT'].max(), 2) for y in YEARS}
    say(f"Peak WBGT in the window by year: {peaks}")
    say(f"Max air T in the window by year: { {y: window(D[y], y)['temp_c'].max() for y in YEARS} }")
    out = T15[~T15.heat_source].sort_values('M')
    say(out[['label', 'M', 'EXT', 'ext_h_2015', 'base_mean', 'base_max', 'base_year_max', 'base_years_any', 'rank_2015']].to_string(index=False))
    say(f"2015 has the most EXTREME hours for {int((out.rank_2015 == 1).sum())} of {len(out)} outdoor profiles")
    top = max(lim[k] for k in OUT)
    yr = []
    for y in YEARS:
        wy = window(D[y], y)
        pkr = wy.loc[wy['WBGT'].idxmax()]
        yr.append(dict(year=y, peak=round(pkr.WBGT, 2), peak_time=f"{pkr.time:%d %b %H:%M}", Tmax=wy['temp_c'].max(),
                       profiles_ext_at_peak=sum(pkr.WBGT >= lim[k] for k in OUT), hours_all_ext=int((wy['WBGT'] >= top).sum()),
                       shoe=int((wy['WBGT'] >= lim['shoe_shiner']).sum()), rickshaw=int((wy['WBGT'] >= lim['rickshaw_driver']).sum()),
                       construction=int((wy['WBGT'] >= lim['construction_laborer']).sum())))
    say(f"Per year (window); hours_all_ext = hours with all {len(OUT)} outdoor profiles at EXTREME (WBGT >= {top:.1f} °C):")
    say(pd.DataFrame(yr).to_string(index=False))
    pd.DataFrame(yr).to_csv('data/revision_years.csv', index=False)
    T15.to_csv('data/revision_profiles.csv', index=False)

    # 3. station comparison (comment 5)
    say()
    say('## 3. ERA5 (Open-Meteo) vs Jinnah International Airport station (NOAA ISD), June')
    sr = []
    for y in (2014, 2015, 2016):
        s = station(y)
        e = D[y][['time', 'temp_c', 'rh_pct', 'wind_ms', 'solar_wm2', 'pressure_hpa', 'WBGT']]
        m = s.merge(e, on='time', suffixes=('_stn', '_era5'))
        raw = station(y, hourly=False)                                    # all reports, incl. half-hourly
        dmax = pd.DataFrame({'stn': raw.groupby(raw['time'].dt.date)['temp_c'].max(),
                             'era5': D[y].groupby(D[y]['time'].dt.date)['temp_c'].max()}).dropna()
        sr.append(dict(year=y, n_hours=len(m), Tmax_bias=round((dmax.era5 - dmax.stn).mean(), 2),
                       T_bias=round((m.temp_c_era5 - m.temp_c_stn).mean(), 2), RH_bias=round((m.rh_pct_era5 - m.rh_pct_stn).mean(), 1),
                       wind_bias=round((m.wind_ms_era5 - m.wind_ms_stn).mean(), 2)))
        if y == 2015:
            m15 = m
            dm = dmax.loc[pd.Timestamp('2015-06-17').date():pd.Timestamp('2015-06-25').date()]
            dm['diff'] = dm.era5 - dm.stn
            say('Daily max air temperature, 17-25 June 2015 (station hourly reports vs ERA5):')
            say(dm.round(1).to_string())
    say(pd.DataFrame(sr).to_string(index=False))

    # station-driven WBGT: station T, RH, wind; ERA5 radiation and pressure
    st_wbgt = {}
    for y in (2014, 2015, 2016):
        s = station(y)
        e = D[y][['time', 'solar_wm2', 'pressure_hpa']]
        m = s.merge(e, on='time').dropna(subset=['wind_ms'])
        st_wbgt[y] = add_wbgt_to_df(m)
    ws = window(st_wbgt[2015], 2015)
    say(f"Station-driven WBGT 18-25 June 2015: {len(ws)} of 192 hours available; peak {ws['WBGT'].max():.2f} °C at {ws.loc[ws['WBGT'].idxmax(), 'time']:%d %b %H:%M}")
    cmp_rows = []
    both = window(D[2015], 2015).merge(ws[['time', 'WBGT']], on='time', suffixes=('_era5', '_stn'))
    say(f"Matched hours {len(both)}: mean WBGT difference station - ERA5 {(both.WBGT_stn - both.WBGT_era5).mean():.2f} °C; "
        f"daily-peak difference mean {(both.groupby(both.time.dt.date).WBGT_stn.max() - both.groupby(both.time.dt.date).WBGT_era5.max()).mean():.2f} °C")
    for k in OUT:
        cmp_rows.append(dict(label=P[k]['label'], EXT=P[k]['thresholds']['extreme'],
                             era5_matched=int((both.WBGT_era5 >= lim[k]).sum()), station_matched=int((both.WBGT_stn >= lim[k]).sum()),
                             stn_2014=int((window(st_wbgt[2014], 2014)['WBGT'] >= lim[k]).sum()),
                             stn_2016=int((window(st_wbgt[2016], 2016)['WBGT'] >= lim[k]).sum())))
    C = pd.DataFrame(cmp_rows)
    say(f"EXTREME hours on the {len(both)} matched hours, ERA5 vs station inputs; station 2014/2016 windows for comparison:")
    say(C.to_string(index=False))
    C.to_csv('data/revision_station.csv', index=False)

    # 4. sensitivity
    say()
    say('## 4. Sensitivity, 18-25 June 2015, outdoor profiles')
    alt = {k: oc.rel(oc.m_twa(P[k]['metabolic_rate_W'], 15, 180.0)) for k in OUT}
    say(f"Resting metabolic rate 180 W instead of 115 W: EXTREME threshold lower by "
        f"{min(lim[k] - alt[k] for k in OUT):.2f}-{max(lim[k] - alt[k] for k in OUT):.2f} °C; "
        f"EXTREME at peak {sum(r.WBGT >= alt[k] for k in OUT)}/{len(OUT)}; "
        f"2015 EXTREME hours {[int((w.WBGT >= alt[k]).sum()) for k in OUT]} vs {[int((w.WBGT >= lim[k]).sum()) for k in OUT]}")
    wr = add_wbgt_to_df(window(pd.read_csv('data/karachi_june_2015.csv', parse_dates=['time']), 2015), urban=0)
    say(f"Rural instead of urban wind profile: peak {wr['WBGT'].max():.2f} °C; mean WBGT change {(wr['WBGT'].values - w['WBGT'].values).mean():.2f} °C")

    # 5. what the submitted version gave, for the response letter
    say()
    say('## 5. Submitted method (linear globe term, Stull wet bulb, author thresholds), same data')
    old = window(D[2015], 2015).copy()
    Tw = (old.temp_c * np.arctan(0.151977 * (old.rh_pct + 8.313659) ** 0.5) + np.arctan(old.temp_c + old.rh_pct)
          - np.arctan(old.rh_pct - 1.676331) + 0.00391838 * old.rh_pct ** 1.5 * np.arctan(0.023101 * old.rh_pct) - 4.686035)
    Tg = old.temp_c + 0.0117 * old.solar_wm2 - 2.8 * old.wind_ms + 2.5
    old_w = 0.7 * Tw + 0.2 * Tg + 0.1 * old.temp_c
    say(f"Old WBGT peak {old_w.max():.2f}; hours with Tg < T: {int((Tg < old.temp_c).sum())} of 192, largest deficit {(old.temp_c - Tg).max():.1f} °C; "
        f"new - old WBGT: mean {(w.WBGT.values - old_w.values).mean():.2f}, max {(w.WBGT.values - old_w.values).max():.2f}")

    open(OUT_MD, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    window(D[2015], 2015).to_csv('data/karachi_2015_with_wbgt.csv', index=False)


if __name__ == '__main__':
    main()
