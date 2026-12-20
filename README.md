
# HeatGuard

Most heat warning systems warn about the weather.  
This one warns about the person standing in it.

A construction laborer and a delivery rider on the same Karachi street corner at the same moment face biologically different emergencies: different metabolic loads, different exposure thresholds, and different physiological limits. No existing system accounts for these differences. HeatGuard does.

**Live:** https://heatguard-pakistan.streamlit.app

---

## What It Does

HeatGuard pulls hourly meteorological data from Open-Meteo and computes Wet-Bulb Globe Temperature (WBGT) with the Liljegren et al. (2008) model: globe temperature and natural wet-bulb temperature are solved from their energy balances (`scripts/liljegren.py`, a Python port of Liljegren's C code). Each of 24 occupation profiles gets risk tiers from the NIOSH (2016) exposure limits for its metabolic rate. Five profiles that also work near furnaces or ovens are flagged, because outdoor WBGT leaves out that heat.

It then generates task-specific safety guidance in English and native Urdu script (اردو) using Gemini 3.6 Flash, calibrated to approximately a fifth-grade literacy level and grounded in realistic workplace microclimates.

The system is retrospectively evaluated against documented conditions of the June 2015 Karachi heatwave, one of the deadliest thermal disasters in modern regional history.

---

## Key Findings from 2015 Validation

Full numbers: `documentation/revision_results.md` (made by `python -m scripts.revision_analysis`).

- **Peak WBGT:** 37.7 °C at 14:00 on 22 June 2015 (ERA5 inputs). With the airport station's temperature, humidity and wind the peak is 34.9 °C at the same hour.
- **Specific to 2015:** for each of the 19 outdoor profiles, the 18–25 June window of 2015 has more EXTREME hours than the same window in any of the other 14 years from 2010 to 2024.
- **Every outdoor profile reached EXTREME** at the peak hour. Heavy outdoor work (construction, road paving) also passes its EXTREME limit for some hours in most ordinary Junes, which is what the NIOSH limits say about that work in Karachi's summer.
- **Reanalysis bias:** ERA5 daily maximum air temperature was 1.0–4.6 °C below the station's during 17–25 June 2015.

---

## Risk tiers

| Tier | WBGT range | Advice |
|---|---|---|
| SAFE | below the NIOSH RAL | no limit |
| MODERATE | RAL to REL | no limit for acclimatized workers; breaks for new or returning workers |
| HIGH | REL to the REL at 15 min of work per hour | work–rest cycle from the NIOSH 45/30/15-minute curves |
| EXTREME | above the REL at 15 min of work per hour | stop or postpone the work |

RAL = 59.9 − 14.1 log₁₀M and REL = 56.7 − 11.5 log₁₀M (M in W). For the shorter work periods M is the time-weighted average of the work rate and rest at 115 W. `REL exceedance` (WBGT − REL) is shown in °C for each job.

---

## Occupation Profiles

24 Pakistan-specific worker categories, each with a metabolic rate and ISO 7243 metabolic class:

Salt pan workers · Steel / glass furnace workers* · Brick kiln workers (Bhatta Mazdoor)* · Tandoor bakers* · Textile mill workers* · Road pavers / asphalt layers · Sewage / manhole workers · Open drain cleaners (Naali safai wala) · Cotton pickers · Fishermen (Machera) · Rickshaw drivers · Scrap collectors (Kabari wala) · Construction laborers · and more.

\* Heat-source jobs. Their tiers use outdoor WBGT only, so they are a lower bound; the app says so in its guidance.

---

## El Niño Sensitivity Mode

In September 2026, the WHO–WMO Joint Programme declared the ongoing El Niño phase a "significant public health threat," with independent projections estimating substantial additional heat mortality globally through early 2027. 

When El Niño mode is toggled on, HeatGuard applies a precautionary +1.2 °C land-temperature anomaly across classifications. This sensitivity scenario is disabled in all retrospective historical validation runs.

---

## Cities Covered (13)

Karachi · Lahore · Islamabad · Peshawar · Quetta · Multan · Faisalabad · Hyderabad · Sukkur · Larkana · Jacobabad · Sibi · Jamshoro

Jacobabad and Sibi are among the hottest cities on earth by peak WBGT and regularly approach theoretical human survival limits.

---

## Project Structure

```text
heatguard/
├── dashboard/
│   └── app.py                     # Streamlit web interface
├── scripts/
│   ├── fetch_weather.py           # Open-Meteo API fetching (13 Pakistani cities)
│   ├── liljegren.py               # Liljegren et al. (2008) WBGT model (port of the C code)
│   ├── wbgt_calculator.py         # Adds WBGT columns to a weather table
│   ├── occupation_classifier.py   # 24 profiles, NIOSH RAL/REL tiers, work periods
│   ├── threshold_check.py         # Profile threshold & NIOSH formula verification
│   ├── sustained_exposure.py      # Multi-day exposure run analysis script
│   ├── revision_analysis.py       # 2015 vs 2010–2024, station comparison, sensitivity
│   ├── make_figures.py            # Draws Fig. 1 (hourly WBGT, 18–25 June 2015)
│   └── guidance_generator.py      # Gemini structured JSON bilingual guidance engine
├── figures/
│   └── fig1_wbgt_2015.png / .pdf  # Fig. 1 of the paper
└── data/
    ├── karachi_june_<year>.csv    # ERA5 (Open-Meteo), Karachi, June 2010–2024
    ├── opkc_isd_<year>.json       # NOAA ISD hourly reports, Jinnah Intl Airport, June 2014–2016
    ├── karachi_2015_heatwave.csv  # 18–25 June 2015 (192 records)
    └── sustained_exposure_2015.csv # EXTREME hours and longest runs per profile (Table II)

```

---

## Run Locally

```bash
git clone [https://github.com/sshizashah13/heatguard.git](https://github.com/sshizashah13/heatguard.git)
cd heatguard
pip install -r requirements.txt
streamlit run dashboard/app.py

```

Add a `.env` file in the root directory with your Gemini API key:

```env
GEMINI_API_KEY=your_key_here

```

---

## References

* Liljegren, J. C., Carhart, R. A., Lawday, P., Tschopp, S., & Sharp, R. (2008). Modeling the Wet Bulb Globe Temperature Using Standard Meteorological Measurements. *Journal of Occupational and Environmental Hygiene*, 5(10), 645–655.
* NIOSH (2016). *Criteria for a Recommended Standard: Occupational Exposure to Heat and Hot Environments*. DHHS (NIOSH) Publication No. 2016-106.
* ISO 7243:2017. *Ergonomics of the thermal environment — Assessment of heat stress using the WBGT (Wet Bulb Globe Temperature) index*.
* Chaudhry, Q. Z., et al. (2015). *Technical Report on Karachi Heat Wave June 2015*. Ministry of Climate Change, Government of Pakistan.
* WHO–WMO Joint Programme (2026). El Niño declared significant public health threat. *Dawn*, September 22, 2026.

---

## Conference

Submitted to the **1st International Conference on Smart Sustainable Infrastructure for Circular Economy and Resource Efficiency (SINCERE-CON 2027)** — MUET Jamshoro

**Author:** Shiza Shah · Department of Computer Science · MUET Jamshoro

**GitHub:** [github.com/sshizashah13/heatguard](https://github.com/sshizashah13/heatguard)

