import math
import pandas as pd

OCCUPATION_PROFILES = {
    # TRANSPORT & ROADS
    'construction_laborer': {
        'label': 'Construction Laborer',
        'metabolic_rate_W': 450,
    },
    'rickshaw_driver': {
        'label': 'Rickshaw Driver',
        'metabolic_rate_W': 280,
    },
    'truck_driver': {
        'label': 'Truck Driver',
        'metabolic_rate_W': 180,
    },
    'road_paver': {
        'label': 'Road Paver / Asphalt Layer',
        'metabolic_rate_W': 470,
        # Works directly on asphalt: surface temp hits 70-75C in Karachi summer
    },

    # STREET ECONOMY
    'street_vendor': {
        'label': 'Street Vendor (Rehri Wala)',
        'metabolic_rate_W': 200,
    },
    'delivery_rider': {
        'label': 'Motorcycle Delivery Rider',
        'metabolic_rate_W': 350,
    },
    'sabzi_mandi_seller': {
        'label': 'Fruit & Vegetable Seller (Sabzi Mandi)',
        'metabolic_rate_W': 220,
        # Outdoor market, standing on concrete, heavy lifting of crates
    },
    'shoe_shiner': {
        'label': 'Shoe Shiner / Mochi',
        'metabolic_rate_W': 160,
        # Crouching on pavement all day; ground-level heat is worse than standing
    },
    'kabari_wala': {
        'label': 'Scrap Collector (Kabari Wala)',
        'metabolic_rate_W': 320,
        # Walks 10-15km daily pushing heavy cart in direct sun
    },

    # AGRICULTURE & FISHING
    'agricultural_worker': {
        'label': 'Agricultural Worker',
        'metabolic_rate_W': 420,
    },
    'cotton_picker': {
        'label': 'Cotton Picker',
        'metabolic_rate_W': 390,
        # Sindh peak cotton season = peak heat season. Bending repeatedly all day.
    },
    'fisherman': {
        'label': 'Fisherman (Machera)',
        'metabolic_rate_W': 350,
        # Sea surface reflects solar radiation; double exposure from above and below
    },
    'salt_pan_worker': {
        'label': 'Salt Pan Worker',
        'metabolic_rate_W': 400,
        # White salt flats reflect ~80% of solar radiation; radiation from above AND below
    },

    # WASTE & SANITATION
    'garbage_collector': {
        'label': 'Sanitation / Garbage Collector',
        'metabolic_rate_W': 380,
    },
    'sweeper': {
        'label': 'Street Sweeper',
        'metabolic_rate_W': 300,
        # Works 5am-9am but also afternoon shifts on asphalt
    },
    'naali_safai': {
        'label': 'Open Drain Cleaner (Naali Safai Wala)',
        'metabolic_rate_W': 400,
        # Crouching in open drains; trapped radiant heat + toxic gases
    },
    'sewage_worker': {
        'label': 'Sewage / Manhole Worker',
        'metabolic_rate_W': 420,
        # Underground manholes trap heat; ambient WBGT underestimates real exposure
    },

    # INDUSTRIAL & MANUFACTURING
    'brick_kiln_worker': {
        'heat_source': True,   # process heat not in outdoor WBGT
        'label': 'Brick Kiln Worker (Bhatta Mazdoor)',
        'metabolic_rate_W': 480,
    },
    'tandoor_baker': {
        'heat_source': True,   # process heat not in outdoor WBGT
        'label': 'Tandoor Baker (Naan Maker)',
        'metabolic_rate_W': 430,
        # Stands over 400C clay oven for 8-10 hours. Radiant heat load is extreme.
    },
    'textile_mill_worker': {
        'heat_source': True,   # process heat not in outdoor WBGT
        'label': 'Textile Mill Worker',
        'metabolic_rate_W': 250,
        # Indoor but humidity from steam + machinery heat — often worse than outside
    },
    'glass_factory_worker': {
        'heat_source': True,   # process heat not in outdoor WBGT
        'label': 'Glass Factory Worker',
        'metabolic_rate_W': 460,
        # Works near 1400C molten glass. Extreme radiant heat even 10 feet away.
    },
    'steel_furnace_worker': {
        'heat_source': True,   # process heat not in outdoor WBGT
        'label': 'Steel / Glass Furnace Worker',
        'metabolic_rate_W': 500,
        # Highest metabolic rate of any occupation in this list
        # Radiant heat from furnace means ambient WBGT massively underestimates exposure
    },
    'cement_factory_worker': {
        'label': 'Cement Factory Worker',
        'metabolic_rate_W': 350,
        # Dust + heat combination. Outdoor loading areas hit extreme temperatures.
    },
    'ice_factory_worker': {
        'label': 'Ice Factory Worker',
        'metabolic_rate_W': 300,
        # Unique thermal shock: moves between freezing cold storage and 45C loading docks
        # Risk is cardiovascular from temperature cycling, not sustained heat alone
    },
}


# El Nino Risk Elevation Mode
# Source: Climate Impact Lab (2026); projects +1.2C above normal land temperatures
# WHO-WMO Joint Programme declared El Nino a "significant public health threat" Sept 2026
EL_NINO_ACTIVE = True
EL_NINO_WBGT_ADJUSTMENT = 1.2

def apply_el_nino_adjustment(wbgt):
    """
    Applies seasonal WBGT correction during active El Nino phases.
    When active, elevates effective WBGT by 1.2C — consistent with
    Climate Impact Lab projections of 44% more extremely hot days.
    """
    if EL_NINO_ACTIVE:
        return round(wbgt + EL_NINO_WBGT_ADJUSTMENT, 2)
    return wbgt

# Tiers from the NIOSH (2016) limits, in degC-WBGT, M = metabolic rate in W:
#   RAL(M) = 59.9 - 14.1 log10(M)   unacclimatized workers
#   REL(M) = 56.7 - 11.5 log10(M)   acclimatized workers
# NIOSH gives the limits for 60, 45, 30 and 15 min of work per hour, the rest of
# the hour spent resting in the same heat; the hourly metabolic rate is then the
# time-weighted average of work and rest.
#   SAFE      WBGT < RAL(M)
#   MODERATE  RAL(M) <= WBGT < REL(M)              new or returning workers at risk
#   HIGH      REL(M) <= WBGT < REL(M with 15 min)  acclimatized workers need rest breaks
#   EXTREME   WBGT >= REL(M with 15 min of work)   above the limit even at 15 min/hour
REST_W = 115.0          # metabolic rate at rest, W
WORK_STEPS = (60, 45, 30, 15)


def ral(m):
    return 59.9 - 14.1 * math.log10(m)


def rel(m):
    return 56.7 - 11.5 * math.log10(m)


def m_twa(m, work_min, rest_w=REST_W):
    return (work_min * m + (60 - work_min) * rest_w) / 60.0


def tier_limits(m, rest_w=REST_W):
    return {'moderate': ral(m), 'high': rel(m), 'extreme': rel(m_twa(m, 15, rest_w))}


def iso7243_class(m, area=1.8):
    # ISO 7243 metabolic rate classes in W/m2, body surface area 1.8 m2
    q = m / area
    return 0 if q < 65 else 1 if q < 130 else 2 if q < 200 else 3 if q < 260 else 4


for _p in OCCUPATION_PROFILES.values():
    _p['limits'] = tier_limits(_p['metabolic_rate_W'])                     # used for classification
    _p['thresholds'] = {k: round(v, 1) for k, v in _p['limits'].items()}  # for display
    _p.setdefault('heat_source', False)

OUTDOOR_PROFILES = [k for k, v in OCCUPATION_PROFILES.items() if not v['heat_source']]


def classify_risk(wbgt, occupation):
    t = OCCUPATION_PROFILES[occupation]['limits']
    if wbgt >= t['extreme']: return 'EXTREME'
    elif wbgt >= t['high']: return 'HIGH'
    elif wbgt >= t['moderate']: return 'MODERATE'
    else: return 'SAFE'


def allowed_work_minutes(wbgt, occupation, acclimatized=True):
    """Longest NIOSH work period per hour (60/45/30/15 min) within the limit; 0 if none."""
    m = OCCUPATION_PROFILES[occupation]['metabolic_rate_W']
    limit = rel if acclimatized else ral
    for w in WORK_STEPS:
        if wbgt < limit(m_twa(m, w)):
            return w
    return 0


def get_work_rest(risk, occupation, wbgt=None):
    """(work, rest) minutes per hour for acclimatized workers."""
    if risk == 'SAFE' or wbgt is None:
        return (60, 0)
    w = allowed_work_minutes(wbgt, occupation)
    return (w, 60 - w)


def rel_exceedance(wbgt, occupation):
    """degC by which WBGT is above the occupation's REL (negative = below)."""
    return round(wbgt - rel(OCCUPATION_PROFILES[occupation]['metabolic_rate_W']), 1)


def low_risk_hours(day_df, occupation, first_hour=5, last_hour=22):
    # working hours below HIGH as (start, end) ranges; if none, the 3 coolest hours
    t = OCCUPATION_PROFILES[occupation]['limits']
    hrs = day_df['time'].dt.hour
    day_df = day_df[(hrs >= first_hour) & (hrs < last_hour)].sort_values('time')
    ok = day_df[day_df['WBGT'] < t['high']]
    found = len(ok) > 0
    if not found:
        ok = day_df.nsmallest(3, 'WBGT').sort_values('time')
    hours = sorted(ok['time'].dt.hour)
    ranges, start, prev = [], None, None
    for h in hours:
        if start is None:
            start = prev = h
        elif h == prev + 1:
            prev = h
        else:
            ranges.append((start, prev + 1))
            start = prev = h
    if start is not None:
        ranges.append((start, prev + 1))
    return ranges, found

def classify_all_occupations(df):
    for occ in OCCUPATION_PROFILES:
        df[f'risk_{occ}'] = df['WBGT'].apply(lambda w: classify_risk(w, occ))
    return df

if __name__ == '__main__':
    df = pd.read_csv('data/karachi_2015_with_wbgt.csv')
    df['time'] = pd.to_datetime(df['time'])
    df = classify_all_occupations(df)

    print("Risk classification complete!\n")
    print("\nHours at EXTREME risk during 2015 heatwave (192 hours total):")
    for occ, profile in OCCUPATION_PROFILES.items():
        extreme_hours = (df[f'risk_{occ}'] == 'EXTREME').sum()
        bar = '█' * extreme_hours
        print(f"  {profile['label']:<45} {extreme_hours:>3} hrs  {bar}")

    df.to_csv('data/karachi_2015_classified.csv', index=False)
    print("\nSaved to data/karachi_2015_classified.csv")