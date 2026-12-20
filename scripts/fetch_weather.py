import os
import requests
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

PAKISTAN_CITIES = {
    'Karachi':     (24.8607,  67.0011),
    'Lahore':      (31.5497,  74.3436),
    'Islamabad':   (33.6844,  73.0479),
    'Peshawar':    (34.0151,  71.5249),
    'Quetta':      (30.1798,  66.9750),
    'Multan':      (30.1575,  71.5249),
    'Faisalabad':  (31.4504,  73.1350),
    'Hyderabad':   (25.3960,  68.3578),
    'Sukkur':      (27.7052,  68.8574),
    'Larkana':     (27.5570,  68.2128),
    'Jacobabad':   (28.2769,  68.4516),
    'Sibi':        (29.5431,  67.8772),
    'Jamshoro':    (25.4305,  68.2802),
}

FORECAST_URL = 'https://api.open-meteo.com/v1/forecast'
ARCHIVE_URL = 'https://archive-api.open-meteo.com/v1/archive'
HOURLY_VARS = 'temperature_2m,relative_humidity_2m,wind_speed_10m,shortwave_radiation,surface_pressure'
RENAME = {
    'temperature_2m': 'temp_c',
    'relative_humidity_2m': 'rh_pct',
    'wind_speed_10m': 'wind_ms',
    'shortwave_radiation': 'solar_wm2',
    'surface_pressure': 'pressure_hpa',
}


def _session():
    retry = Retry(
        total=2,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=('GET',),
        respect_retry_after_header=False,
    )
    s = requests.Session()
    s.mount('https://', HTTPAdapter(max_retries=retry))
    return s


_SESSION = _session()


def _to_df(block):
    df = pd.DataFrame(block['hourly'])
    df['time'] = pd.to_datetime(df['time'])
    return df.rename(columns=RENAME)


def _base_params():
    return {
        'hourly': HOURLY_VARS,
        'timezone': 'Asia/Karachi',
        'wind_speed_unit': 'ms',
    }


def fetch_weather(start_date=None, end_date=None, city='Karachi'):
    lat, lon = PAKISTAN_CITIES.get(city, PAKISTAN_CITIES['Karachi'])
    params = {**_base_params(), 'latitude': lat, 'longitude': lon}

    if start_date:
        url = ARCHIVE_URL
        params['start_date'] = start_date
        params['end_date'] = end_date
    else:
        url = FORECAST_URL

    response = _SESSION.get(url, params=params, timeout=30)
    response.raise_for_status()
    return _to_df(response.json())


def fetch_all_cities_live(cities=None):
    # all cities in one request (open-meteo takes comma-separated lat/lon)
    cities = list(cities or PAKISTAN_CITIES)
    coords = [PAKISTAN_CITIES[c] for c in cities]
    params = {
        **_base_params(),
        'latitude': ','.join(str(lat) for lat, _ in coords),
        'longitude': ','.join(str(lon) for _, lon in coords),
    }
    response = _SESSION.get(FORECAST_URL, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()
    if isinstance(data, dict):
        data = [data]
    return {c: _to_df(block) for c, block in zip(cities, data)}


if __name__ == '__main__':

    os.makedirs('data', exist_ok=True)

    # Live forecast
    df_live = fetch_weather(city='Karachi')
    df_live.to_csv('data/karachi_live.csv', index=False)
    print(f"Live data: {len(df_live)} rows")
    print(df_live.head())

    # 2015 heatwave historical archive
    df_2015 = fetch_weather('2015-06-18', '2015-06-25', city='Karachi')
    df_2015.to_csv('data/karachi_2015_heatwave.csv', index=False)
    print(f"\n2015 heatwave data: {len(df_2015)} rows")
    print(df_2015.head())
