"""Urdu check by native speakers (reviewer comment 7).

python -m scripts.urdu_review_kit form                 -> documentation/urdu_review_form.xlsx
python -m scripts.urdu_review_kit summary a.xlsx b.xlsx -> mean scores per item and overall

Items: the fixed officials' text for 2015 scenarios across tiers and jobs, the fixed
worker advice used when the AI service fails, and the danger line. Gemini worker
outputs can be pasted into the empty rows at the end (Item column 'AI-1', ...).
"""
import sys

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from scripts.guidance_generator import official_guidance, DANGER_EN, DANGER_UR
from scripts.occupation_classifier import OCCUPATION_PROFILES as P, classify_risk, low_risk_hours
from scripts.wbgt_calculator import add_wbgt_to_df

SCENARIOS = [  # (profile, time in June 2015)
    ('construction_laborer', '2015-06-22 14:00'),
    ('rickshaw_driver', '2015-06-20 11:00'),
    ('street_vendor', '2015-06-24 17:00'),
    ('delivery_rider', '2015-06-18 09:00'),
    ('salt_pan_worker', '2015-06-21 13:00'),
    ('shoe_shiner', '2015-06-19 08:00'),
    ('fisherman', '2015-06-23 06:00'),
    ('glass_factory_worker', '2015-06-25 10:00'),
    ('brick_kiln_worker', '2015-06-22 07:00'),
    ('sweeper', '2015-06-18 06:00'),
]
FALLBACK_EN = ("• Do your heaviest work in the cooler hours. Take short breaks in shade.\n"
               "• Drink water or ORS every 15-20 minutes. Put a wet cloth on your head and neck.")
FALLBACK_UR = ("• سب سے بھاری کام ٹھنڈے وقت میں کریں۔ تھوڑی تھوڑی دیر چھاؤں میں آرام کریں۔\n"
               "• ہر 15-20 منٹ بعد پانی یا او آر ایس پیئیں۔ سر اور گردن پر گیلا کپڑا رکھیں۔")
QUESTIONS = ['Same meaning as English (1-5)', 'Easy for a worker to understand (1-5)',
             'Natural spoken Urdu (1-5)']
N_AI = 5


def items():
    df = add_wbgt_to_df(pd.read_csv('data/karachi_2015_heatwave.csv', parse_dates=['time']))
    out = []
    for key, t in SCENARIOS:
        row = df[df['time'] == pd.Timestamp(t)].iloc[0]
        day = df[df['time'].dt.date == row['time'].date()]
        risk = classify_risk(row['WBGT'], key)
        ranges, found = low_risk_hours(day, key)
        en, ur = official_guidance(P[key]['label'], risk, row['WBGT'], row['time'], ranges, found)
        out.append((f'O-{len(out) + 1}', f"Officials: {P[key]['label']}, {risk}", en, ur))
    out.append(('W-1', 'Worker advice when AI is unavailable', FALLBACK_EN, FALLBACK_UR))
    out.append(('W-2', 'Danger signs line (every worker message)', DANGER_EN, DANGER_UR))
    return out


def form(path='documentation/urdu_review_form.xlsx'):
    wb = Workbook()
    info = wb.active
    info.title = 'Reviewer'
    for i, (k, v) in enumerate([
        ('Reviewer name', ''), ('First language', ''), ('City', ''), ('Date', ''),
        ('', ''),
        ('How to rate', 'Read the Urdu as a worker in Karachi would. 5 = fully correct and natural, '
                        '3 = understandable but awkward or partly wrong, 1 = wrong or not understandable.'),
        ('', 'Write the exact words you would change and your wording in the last column.'),
        ('', 'Please do not discuss your ratings with other reviewers before you finish.')], 1):
        info.cell(i, 1, k).font = Font(bold=True)
        info.cell(i, 2, v).alignment = Alignment(wrap_text=True)
    info.column_dimensions['A'].width, info.column_dimensions['B'].width = 18, 90

    ws = wb.create_sheet('Ratings')
    head = ['Item', 'What it is', 'English', 'Urdu'] + QUESTIONS + ['Errors / your wording']
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill('solid', fgColor='DDDDDD')
        c.alignment = Alignment(wrap_text=True, vertical='top')
    rows = items() + [(f'AI-{i}', 'Gemini worker advice (paste English and Urdu)', '', '') for i in range(1, N_AI + 1)]
    for r in rows:
        ws.append(list(r) + [None] * len(QUESTIONS) + [''])
    dv = DataValidation(type='whole', operator='between', formula1='1', formula2='5', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f'E2:G{ws.max_row}')
    for col, w in zip('ABCDEFGH', (7, 26, 48, 48, 12, 12, 12, 40)):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
        row[3].alignment = Alignment(wrap_text=True, vertical='top', horizontal='right', readingOrder=2)
        row[3].font = Font(name='Noto Nastaliq Urdu', size=12)
    ws.freeze_panes = 'C2'
    wb.save(path)
    return path, len(rows)


def summary(paths):
    frames = []
    for p in paths:
        d = pd.read_excel(p, sheet_name='Ratings')
        d['reviewer'] = p
        frames.append(d)
    d = pd.concat(frames)
    d = d[d[QUESTIONS].notna().any(axis=1)]
    per_item = d.groupby('Item')[QUESTIONS].mean().round(2)
    print(f'{d.reviewer.nunique()} reviewers, {d.Item.nunique()} items rated')
    print(per_item.to_string())
    print('Overall mean:', d[QUESTIONS].mean().round(2).to_dict())
    print('Items with any score <= 3:', sorted(d.loc[(d[QUESTIONS] <= 3).any(axis=1), 'Item'].unique()))
    for _, r in d[d['Errors / your wording'].notna() & (d['Errors / your wording'] != '')].iterrows():
        print(f"{r.Item} ({r.reviewer}): {r['Errors / your wording']}")


if __name__ == '__main__':
    if sys.argv[1] == 'form':
        print('Saved %s with %d items' % form())
    else:
        summary(sys.argv[2:])
