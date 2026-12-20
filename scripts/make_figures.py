# Fig 1: hourly WBGT, Karachi 18-25 June 2015, with the same hours of 14 other years
# run from repo root after scripts/revision_analysis.py:  python scripts/make_figures.py
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.wbgt_calculator import add_wbgt_to_df
from scripts.occupation_classifier import OCCUPATION_PROFILES
from scripts.revision_analysis import june, window, station, BASE_YEARS

REFERENCE_PROFILES = ['construction_laborer', 'rickshaw_driver', 'shoe_shiner']


def fig1(out_dir='figures'):
    os.makedirs(out_dir, exist_ok=True)
    df = window(june(2015), 2015).reset_index(drop=True)
    # same hour of the same days in the other years
    base = []
    for y in BASE_YEARS:
        b = window(june(y), y).reset_index(drop=True)
        base.append(b['WBGT'].values)
    base = pd.DataFrame(base).T
    s = station(2015)
    e = june(2015)[['time', 'solar_wm2', 'pressure_hpa']]
    st = add_wbgt_to_df(s.merge(e, on='time').dropna(subset=['wind_ms']))
    st = window(st, 2015)
    peak = df.loc[df['WBGT'].idxmax()]

    fig, ax = plt.subplots(figsize=(7.0, 3.3))
    ax.axvspan(pd.Timestamp('2015-06-19'), pd.Timestamp('2015-06-24'), color='0.93', zorder=0,
               label='PMD heatwave window (19–23 June)')
    ax.fill_between(df['time'], base.min(axis=1), base.max(axis=1), color='#7f8c8d', alpha=0.25, lw=0,
                    label='Range of the same hours, 2010–2024 excl. 2015')
    ax.plot(df['time'], df['WBGT'], color='#c0392b', lw=1.4, label='WBGT 2015, ERA5 inputs')
    ax.scatter(st['time'], st['WBGT'], s=4, color='#1f4e79', zorder=3, label='WBGT 2015, airport station inputs')
    for key, ls in zip(REFERENCE_PROFILES, ['--', '-.', ':']):
        p = OCCUPATION_PROFILES[key]
        ax.axhline(p['limits']['extreme'], color='0.25', lw=0.9, ls=ls,
                   label=f"EXTREME, {p['label']} ({p['thresholds']['extreme']:.1f} °C)")
    ax.annotate(f"Peak {peak['WBGT']:.1f} °C\n{peak['time']:%d June %H:%M}",
                xy=(peak['time'], peak['WBGT']), xytext=(-62, 2), textcoords='offset points',
                fontsize=7.5, va='top', bbox=dict(fc='white', ec='none', alpha=0.9, pad=1.5))
    ax.set_ylabel('WBGT (°C)')
    ax.set_ylim(24, 39)
    ax.set_xlim(df['time'].min(), df['time'].max())
    ax.xaxis.set_major_locator(mdates.DayLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d Jun'))
    ax.tick_params(labelsize=8)
    ax.grid(axis='y', color='0.85', lw=0.6)
    ax.legend(fontsize=6.5, loc='lower center', ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.62))
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    for ext in ('png', 'pdf'):
        fig.savefig(os.path.join(out_dir, f'fig1_wbgt_2015.{ext}'), dpi=300, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    fig1()
    print('Saved figures/fig1_wbgt_2015.png and .pdf')
