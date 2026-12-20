# Revision results (Liljegren WBGT, NIOSH-derived tiers)

## 1. June 2015 heatwave, 18-25 June (192 h), ERA5 via Open-Meteo
WBGT range 27.24-37.74 °C; peak 37.74 °C at 22 Jun 14:00
Peak hour inputs: T 39.7 °C, RH 39 %, wind10 0.8 m/s, SW 866.0 W/m2, Tg 61.3, Tnwb 30.7, Tpsy 27.0
Tg - T: sunlit hours (SW>300) mean 11.3, min 6.6; night (SW=0) mean -0.4
Tnwb - Tpsy: sunlit mean 1.52, max 3.74
Daily maxima:
            Tmax  WBGTmax
time                     
2015-06-18  36.6    33.23
2015-06-19  37.9    33.46
2015-06-20  39.4    33.46
2015-06-21  41.0    34.26
2015-06-22  40.3    37.74
2015-06-23  37.9    33.26
2015-06-24  34.0    32.11
2015-06-25  35.0    32.97
Outdoor profiles at EXTREME at the peak hour: 19 of 19; not EXTREME: []
Tier at peak by profile: {'construction_laborer': 'EXTREME', 'rickshaw_driver': 'EXTREME', 'truck_driver': 'EXTREME', 'road_paver': 'EXTREME', 'street_vendor': 'EXTREME', 'delivery_rider': 'EXTREME', 'sabzi_mandi_seller': 'EXTREME', 'shoe_shiner': 'EXTREME', 'kabari_wala': 'EXTREME', 'agricultural_worker': 'EXTREME', 'cotton_picker': 'EXTREME', 'fisherman': 'EXTREME', 'salt_pan_worker': 'EXTREME', 'garbage_collector': 'EXTREME', 'sweeper': 'EXTREME', 'naali_safai': 'EXTREME', 'sewage_worker': 'EXTREME', 'cement_factory_worker': 'EXTREME', 'ice_factory_worker': 'EXTREME'}

## 2. Same window (18-25 June) in 14 other years, 2010-2024 except 2015
Peak WBGT in the window by year: {2010: np.float64(31.2), 2011: np.float64(32.35), 2012: np.float64(31.12), 2013: np.float64(31.65), 2014: np.float64(32.55), 2015: np.float64(37.74), 2016: np.float64(33.3), 2017: np.float64(31.77), 2018: np.float64(31.48), 2019: np.float64(32.03), 2020: np.float64(32.51), 2021: np.float64(31.46), 2022: np.float64(35.76), 2023: np.float64(31.89), 2024: np.float64(33.76)}
Max air T in the window by year: {2010: np.float64(33.5), 2011: np.float64(34.0), 2012: np.float64(33.2), 2013: np.float64(34.0), 2014: np.float64(34.8), 2015: np.float64(41.0), 2016: np.float64(36.3), 2017: np.float64(32.7), 2018: np.float64(32.6), 2019: np.float64(33.3), 2020: np.float64(33.7), 2021: np.float64(32.6), 2022: np.float64(34.5), 2023: np.float64(32.8), 2024: np.float64(38.5)}
                                 label   M  EXT  ext_h_2015  base_mean  base_max  base_year_max  base_years_any  rank_2015
                   Shoe Shiner / Mochi 160 32.5          40        2.6        28           2024               4          1
                          Truck Driver 180 32.3          47        3.4        33           2024               6          1
            Street Vendor (Rehri Wala) 200 32.2          49        4.4        37           2024               6          1
Fruit & Vegetable Seller (Sabzi Mandi) 220 32.0          52        5.7        41           2024               7          1
                       Rickshaw Driver 280 31.5          63       11.8        52           2024              11          1
                        Street Sweeper 300 31.3          65       14.4        53           2024              12          1
                    Ice Factory Worker 300 31.3          65       14.4        53           2024              12          1
         Scrap Collector (Kabari Wala) 320 31.2          69       16.9        57           2024              13          1
                   Fisherman (Machera) 350 30.9          72       22.9        64           2024              14          1
             Motorcycle Delivery Rider 350 30.9          72       22.9        64           2024              14          1
                 Cement Factory Worker 350 30.9          72       22.9        64           2024              14          1
        Sanitation / Garbage Collector 380 30.7          76       28.8        67           2024              14          1
                         Cotton Picker 390 30.7          76       31.0        67           2024              14          1
                       Salt Pan Worker 400 30.6          76       33.0        67           2024              14          1
 Open Drain Cleaner (Naali Safai Wala) 400 30.6          76       33.0        67           2024              14          1
                   Agricultural Worker 420 30.5          77       37.1        70           2024              14          1
               Sewage / Manhole Worker 420 30.5          77       37.1        70           2024              14          1
                  Construction Laborer 450 30.3          82       42.4        71           2024              14          1
            Road Paver / Asphalt Layer 470 30.1          85       46.4        73           2024              14          1
2015 has the most EXTREME hours for 19 of 19 outdoor profiles
Per year (window); hours_all_ext = hours with all 19 outdoor profiles at EXTREME (WBGT >= 32.54 °C):
 year  peak    peak_time  Tmax  profiles_ext_at_peak  hours_all_ext  shoe  rickshaw  construction
 2010 31.20 25 Jun 14:00  33.5                    12              0     0         0            44
 2011 32.35 18 Jun 14:00  34.0                    18              0     0         9            24
 2012 31.12 23 Jun 15:00  33.2                    11              0     0         0            23
 2013 31.65 18 Jun 13:00  34.0                    15              0     0         4            32
 2014 32.55 20 Jun 14:00  34.8                    19              1     1        25            59
 2015 37.74 22 Jun 14:00  41.0                    19             40    40        63            82
 2016 33.30 25 Jun 14:00  36.3                    19              5     5        11            31
 2017 31.77 25 Jun 14:00  32.7                    15              0     0         4            40
 2018 31.48 19 Jun 13:00  32.6                    15              0     0         1            42
 2019 32.03 22 Jun 13:00  33.3                    16              0     0        12            58
 2020 32.51 24 Jun 14:00  33.7                    18              0     0        35            63
 2021 31.46 18 Jun 14:00  32.6                    14              0     0         0            19
 2022 35.76 23 Jun 11:00  34.5                    19              3     3         5            41
 2023 31.89 25 Jun 13:00  32.8                    15              0     0         7            47
 2024 33.76 24 Jun 14:00  38.5                    19             28    28        52            71

## 3. ERA5 (Open-Meteo) vs Jinnah International Airport station (NOAA ISD), June
Daily max air temperature, 17-25 June 2015 (station hourly reports vs ERA5):
             stn  era5  diff
time                        
2015-06-17  37.0  35.1  -1.9
2015-06-18  39.0  36.6  -2.4
2015-06-19  40.0  37.9  -2.1
2015-06-20  44.0  39.4  -4.6
2015-06-21  42.0  41.0  -1.0
2015-06-22  42.0  40.3  -1.7
2015-06-23  41.0  37.9  -3.1
2015-06-24  37.0  34.0  -3.0
2015-06-25  36.5  35.0  -1.5
 year  n_hours  Tmax_bias  T_bias  RH_bias  wind_bias
 2014      678      -1.95   -1.33      9.3      -0.51
 2015      679      -1.55   -1.28     11.2      -0.61
 2016      663      -2.00   -1.07      9.7       0.40
Station-driven WBGT 18-25 June 2015: 183 of 192 hours available; peak 34.91 °C at 22 Jun 14:00
Matched hours 183: mean WBGT difference station - ERA5 -0.53 °C; daily-peak difference mean -0.19 °C
EXTREME hours on the 183 matched hours, ERA5 vs station inputs; station 2014/2016 windows for comparison:
                                 label  EXT  era5_matched  station_matched  stn_2014  stn_2016
                  Construction Laborer 30.3            81               71        59        35
                       Rickshaw Driver 31.5            62               55        29        11
                          Truck Driver 32.3            46               37        14         4
            Road Paver / Asphalt Layer 30.1            83               73        61        37
            Street Vendor (Rehri Wala) 32.2            48               41        16         5
             Motorcycle Delivery Rider 30.9            71               62        48        22
Fruit & Vegetable Seller (Sabzi Mandi) 32.0            51               43        21         5
                   Shoe Shiner / Mochi 32.5            39               33        12         3
         Scrap Collector (Kabari Wala) 31.2            68               59        38        16
                   Agricultural Worker 30.5            76               68        54        34
                         Cotton Picker 30.7            75               67        53        28
                   Fisherman (Machera) 30.9            71               62        48        22
                       Salt Pan Worker 30.6            75               67        53        30
        Sanitation / Garbage Collector 30.7            75               65        51        27
                        Street Sweeper 31.3            64               55        31        14
 Open Drain Cleaner (Naali Safai Wala) 30.6            75               67        53        30
               Sewage / Manhole Worker 30.5            76               68        54        34
                 Cement Factory Worker 30.9            71               62        48        22
                    Ice Factory Worker 31.3            64               55        31        14

## 4. Sensitivity, 18-25 June 2015, outdoor profiles
Resting metabolic rate 180 W instead of 115 W: EXTREME threshold lower by 1.07-1.63 °C; EXTREME at peak 19/19; 2015 EXTREME hours [110, 86, 75, 115, 76, 100, 77, 72, 96, 105, 102, 100, 103, 102, 92, 103, 105, 100, 92] vs [82, 63, 47, 85, 49, 72, 52, 40, 69, 77, 76, 72, 76, 76, 65, 76, 77, 72, 65]
Rural instead of urban wind profile: peak 37.41 °C; mean WBGT change -0.09 °C

## 5. Submitted method (linear globe term, Stull wet bulb, author thresholds), same data
Old WBGT peak 33.65; hours with Tg < T: 162 of 192, largest deficit 13.3 °C; new - old WBGT: mean 2.02, max 4.09
