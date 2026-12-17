# Fig 1: hourly WBGT, Karachi 18-25 June 2015
# run from repo root: python scripts/make_figures.py  (needs matplotlib)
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

REFERENCE_PROFILES = ['steel_furnace_worker', 'construction_laborer', 'truck_driver']


def fig1(df, out_dir='figures'):
    os.makedirs(out_dir, exist_ok=True)
    daily = df.groupby(df['time'].dt.date)['WBGT'].agg(['max', 'idxmax'])
    peak = df.loc[df['WBGT'].idxmax()]

    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    ax.axvspan(pd.Timestamp('2015-06-19'), pd.Timestamp('2015-06-24'),
               color='0.92', zorder=0, label='PMD heatwave window (19–23 June)')
    ax.plot(df['time'], df['WBGT'], color='#c0392b', lw=1.4, label='Estimated WBGT (hourly)')
    ax.scatter(df.loc[daily['idxmax'], 'time'], daily['max'], s=14, color='#c0392b',
               zorder=3, label='Daily peak')

    styles = ['--', '-.', ':']
    for key, ls in zip(REFERENCE_PROFILES, styles):
        p = OCCUPATION_PROFILES[key]
        ax.axhline(p['thresholds']['extreme'], color='0.3', lw=0.9, ls=ls,
                   label=f"EXTREME threshold, {p['label']} ({p['thresholds']['extreme']} °C)")

    ax.annotate(f"Peak {peak['WBGT']:.2f} °C\n{peak['time']:%d June %H:%M}",
                xy=(peak['time'], peak['WBGT']), xytext=(12, -4), textcoords='offset points',
                fontsize=7.5, va='top', bbox=dict(fc='white', ec='none', alpha=0.9, pad=1.5))

    ax.set_ylabel('WBGT (°C)')
    ax.set_ylim(24, 36)
    ax.set_xlim(df['time'].min(), df['time'].max())
    ax.xaxis.set_major_locator(mdates.DayLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d Jun'))
    ax.tick_params(labelsize=8)
    ax.grid(axis='y', color='0.85', lw=0.6)
    ax.legend(fontsize=6.5, loc='lower center', ncol=2, frameon=False,
              bbox_to_anchor=(0.5, -0.52))
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    fig.tight_layout()

    for ext in ('png', 'pdf'):
        fig.savefig(os.path.join(out_dir, f'fig1_wbgt_2015.{ext}'), dpi=300, bbox_inches='tight')
    plt.close(fig)
    return daily['max'].round(2)


if __name__ == '__main__':
    df = pd.read_csv('data/karachi_2015_heatwave.csv')
    df['time'] = pd.to_datetime(df['time'])
    df = add_wbgt_to_df(df)
    print(fig1(df).to_string())
    print('Saved figures/fig1_wbgt_2015.png and .pdf')
