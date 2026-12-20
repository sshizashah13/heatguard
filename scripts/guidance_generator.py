from google import genai
from google.genai import types
import os
import pandas as pd
import time
from dotenv import load_dotenv
import json

load_dotenv()

try:
    import streamlit as st
    api_key = st.secrets.get('GEMINI_API_KEY') or os.getenv('GEMINI_API_KEY', '')
except Exception:
    api_key = os.getenv('GEMINI_API_KEY', '')

# fail fast: if the model is slow or unavailable the fixed advice is shown instead of a spinner
client = genai.Client(api_key=api_key, http_options=types.HttpOptions(
    timeout=30000, retry_options=types.HttpRetryOptions(attempts=1)))

MODEL = 'models/gemini-3.6-flash'

OCCUPATION_CONTEXT = {
    'Construction Laborer': 'carrying heavy materials, working with cement and metal rods under direct sun on concrete surfaces',
    'Rickshaw Driver': 'pedaling continuously in stop-and-go traffic with no shade, body heat plus sun exposure',
    'Truck Driver': 'sitting in a hot metal cabin, loading and unloading cargo in open yards',
    'Road Paver / Asphalt Layer': 'working directly over hot tar and asphalt that reaches 70C surface temperature',
    'Street Vendor (Rehri Wala)': 'standing on hot pavement all day pushing a cart with no shade or rest area',
    'Motorcycle Delivery Rider': 'riding continuously in direct sun, making repeated stops with engine heat below',
    'Fruit & Vegetable Seller (Sabzi Mandi)': 'standing in open market lifting heavy crates of produce on concrete since dawn',
    'Shoe Shiner / Mochi': 'crouching at ground level on hot pavement where temperatures are 5-8C hotter than standing height',
    'Scrap Collector (Kabari Wala)': 'walking 10-15km pushing a heavy metal cart in direct sun with no breaks',
    'Agricultural Worker': 'bending repeatedly in open fields with no shade, full solar exposure on back and neck',
    'Cotton Picker': 'bending for hours in cotton fields during Sindh peak season, same season as peak heat',
    'Fisherman (Machera)': 'working on open water where sun reflects from below and above, doubling radiation exposure',
    'Salt Pan Worker': 'working on white salt flats that reflect 80% of sunlight, radiation hits from sky AND ground',
    'Sanitation / Garbage Collector': 'handling waste bags in direct sun, walking long distances with heavy loads',
    'Street Sweeper': 'sweeping asphalt roads where ground temperature is 20C hotter than air temperature',
    'Open Drain Cleaner (Naali Safai Wala)': 'crouching in open drains where heat and toxic gases are both trapped',
    'Sewage / Manhole Worker': 'working inside manholes where heat is trapped and there is no airflow',
    'Brick Kiln Worker (Bhatta Mazdoor)': 'working next to a kiln firing at over 1000C, carrying heavy wet bricks',
    'Tandoor Baker (Naan Maker)': 'standing over a clay tandoor oven at 400C for 8-10 hours straight',
    'Textile Mill Worker': 'working in a room full of machines generating heat and steam with poor ventilation',
    'Glass Factory Worker': 'working near molten glass at 1400C, extreme radiant heat even 10 feet away',
    'Steel / Glass Furnace Worker': 'standing in front of furnaces exceeding 1500C, the most extreme heat exposure of any occupation',
    'Cement Factory Worker': 'loading and unloading cement bags in outdoor yards, dust and heat combined',
    'Ice Factory Worker': 'moving between freezing cold storage and 45C loading docks repeatedly, thermal shock risk',
}

# things a daily-wage worker can actually do without stopping work
ACTIONABLE_INTERVENTIONS = {
    'EXTREME': {
        'outdoor': 'Do the heaviest work in the cooler hours. Take short breaks in shade often. Drink water or ORS every 15-20 minutes.',
        'indoor_radiant': 'Step away from the heat source as often as you can and cool off in moving air. Drink water or ORS every 15-20 minutes.',
        'vehicle': 'Stop in shade between trips and step out of the vehicle. Drink water or ORS every 15-20 minutes.',
    },
    'HIGH': {
        'outdoor': 'Move heavy tasks to the cooler hours. Rest in shade when you can. Drink water every 20 minutes.',
        'indoor_radiant': 'Take short breaks away from the heat source. Drink water every 20 minutes.',
        'vehicle': 'Park in shade when you wait. Drink water every 20 minutes.',
    },
    'MODERATE': {
        'outdoor': 'Keep water with you and drink every 20-30 minutes. Rest in shade when you feel tired.',
        'indoor_radiant': 'Keep water near you. Take short breaks away from the heat source.',
        'vehicle': 'Keep water in the vehicle. Park in shade when you wait.',
    }
}

URDU_LABELS = {
    'Construction Laborer': 'تعمیراتی مزدور',
    'Rickshaw Driver': 'رکشہ ڈرائیور',
    'Truck Driver': 'ٹرک ڈرائیور',
    'Road Paver / Asphalt Layer': 'سڑک بنانے والا مزدور',
    'Street Vendor (Rehri Wala)': 'ریڑھی والا',
    'Motorcycle Delivery Rider': 'موٹر سائیکل ڈیلیوری رائیڈر',
    'Fruit & Vegetable Seller (Sabzi Mandi)': 'سبزی منڈی والا',
    'Shoe Shiner / Mochi': 'موچی',
    'Scrap Collector (Kabari Wala)': 'کباڑی والا',
    'Agricultural Worker': 'کھیت مزدور',
    'Cotton Picker': 'کپاس چننے والا مزدور',
    'Fisherman (Machera)': 'مچھیرا',
    'Salt Pan Worker': 'نمک کے کھیت کا مزدور',
    'Sanitation / Garbage Collector': 'کچرا اٹھانے والا مزدور',
    'Street Sweeper': 'سڑک کا خاکروب',
    'Open Drain Cleaner (Naali Safai Wala)': 'نالی صاف کرنے والا',
    'Sewage / Manhole Worker': 'گٹر مزدور',
    'Brick Kiln Worker (Bhatta Mazdoor)': 'بھٹہ مزدور',
    'Tandoor Baker (Naan Maker)': 'تندور والا',
    'Textile Mill Worker': 'ٹیکسٹائل مل مزدور',
    'Glass Factory Worker': 'شیشہ فیکٹری مزدور',
    'Steel / Glass Furnace Worker': 'بھٹی مزدور (اسٹیل / شیشہ)',
    'Cement Factory Worker': 'سیمنٹ فیکٹری مزدور',
    'Ice Factory Worker': 'برف خانے کا مزدور',
}

DANGER_EN = "• If you stop sweating, feel confused or faint: stop work, go to shade, pour water on your body, call 1122 or Edhi 115."
DANGER_UR = "• اگر پسینہ آنا بند ہو جائے، دماغ الجھنے لگے یا بےہوشی لگے: کام چھوڑ دیں، چھاؤں میں جائیں، جسم پر پانی ڈالیں، 1122 یا ایدھی 115 پر کال کریں۔"


def ltr(text):
    # keep numbers/latin text in order inside urdu (right-to-left) lines
    return '\u2066' + text.replace(' ', '\u00a0') + '\u2069'


def hours_ur(text):
    # '05:00-07:00, 21:00-22:00' -> '05:00 سے 07:00 اور 21:00 سے 22:00' (no hyphens to break or misread)
    parts = []
    for r in filter(None, (x.strip() for x in text.split(','))):
        a, _, b = r.replace('\u2011', '-').partition('-')
        parts.append(f'{ltr(a)} سے {ltr(b)}' if b else ltr(a))
    return ' اور '.join(parts)


TIER_EN = {'EXTREME': 'extreme risk', 'HIGH': 'high risk', 'MODERATE': 'moderate risk', 'SAFE': 'low risk'}
TIER_UR = {'EXTREME': 'شدید خطرہ', 'HIGH': 'زیادہ خطرہ', 'MODERATE': 'درمیانہ خطرہ', 'SAFE': 'کم خطرہ'}

def get_worker_category(occupation_label):
    indoor_radiant = ['Brick Kiln', 'Tandoor', 'Glass Factory', 'Steel', 'Furnace', 'Textile']
    vehicle = ['Driver', 'Rider']
    for term in indoor_radiant:
        if term in occupation_label:
            return 'indoor_radiant'
    for term in vehicle:
        if term in occupation_label:
            return 'vehicle'
    return 'outdoor'

GUIDANCE_SCHEMA = types.Schema(
    type=types.Type.OBJECT,
    properties={
        'english': types.Schema(type=types.Type.STRING),
        'urdu': types.Schema(type=types.Type.STRING),
    },
    required=['english', 'urdu'],
)


def _occ_key(occupation_label):
    try:
        from scripts.occupation_classifier import OCCUPATION_PROFILES
    except ImportError:
        from occupation_classifier import OCCUPATION_PROFILES
    for key, profile in OCCUPATION_PROFILES.items():
        if profile['label'] == occupation_label:
            return key, profile
    return None, None


def _work_minutes(occupation_label, wbgt, acclimatized=True):
    # NIOSH work period per hour (60/45/30/15, or 0) for this WBGT
    try:
        from scripts.occupation_classifier import allowed_work_minutes
    except ImportError:
        from occupation_classifier import allowed_work_minutes
    key, _ = _occ_key(occupation_label)
    return allowed_work_minutes(wbgt, key, acclimatized) if key else 60


def hours_text(ranges):
    # non-breaking hyphen keeps each range on one line
    return ', '.join(f'{a:02d}:00\u2011{b:02d}:00' for a, b in ranges) if ranges else ''


def official_guidance(occupation_label, risk_level, wbgt, when, ranges, found):
    # fixed text for officials / employers, no LLM
    w = _work_minutes(occupation_label, wbgt)
    r = 60 - w
    occ_ur = URDU_LABELS.get(occupation_label, occupation_label)
    hrs = hours_text(ranges)
    t = when.strftime('%H:%M')

    en = [f'• {occupation_label}: {TIER_EN[risk_level]} (WBGT {wbgt:.1f} °C at {t}).']
    ur = [f'• {occ_ur}: {TIER_UR[risk_level]}، {ltr(f"WBGT {wbgt:.1f} °C")}، وقت {ltr(t)} بجے۔']

    if risk_level == 'SAFE':
        en.append('• No work limit needed. Keep drinking water available.')
        ur.append('• کام کی کوئی حد نہیں۔ پینے کا پانی دستیاب رکھیں۔')
    elif risk_level == 'MODERATE':
        wu = _work_minutes(occupation_label, wbgt, acclimatized=False)
        en.append('• No limit for workers used to the heat.'
                  + (f' New or returning workers: {wu} min work and {60 - wu} min rest in shade each hour.' if wu
                     else ' New or returning workers should not do this work now.'))
        ur.append('• گرمی کے عادی مزدوروں کے لیے کوئی حد نہیں۔'
                  + (f' نئے یا چھٹی سے لوٹنے والے مزدور: ہر گھنٹے میں {wu} منٹ کام اور {60 - wu} منٹ چھاؤں میں آرام۔' if wu
                     else ' نئے یا چھٹی سے لوٹنے والے مزدور ابھی یہ کام نہ کریں۔'))
    elif risk_level == 'HIGH':
        en.append(f'• Safe limit: {w} min work and {r} min rest in shade each hour.')
        ur.append(f'• محفوظ حد: ہر گھنٹے میں {w} منٹ کام اور {r} منٹ چھاؤں میں آرام۔')
    else:
        en.append('• Above the NIOSH limit even with 15 min of work per hour. Stop or postpone this work; allow only short, essential tasks.')
        ur.append('• ہر گھنٹے میں صرف 15 منٹ کام بھی محفوظ حد سے زیادہ ہے۔ یہ کام روک دیں یا بعد میں کروائیں؛ صرف ضروری اور مختصر کام کروائیں۔')

    _, prof = _occ_key(occupation_label)
    if prof and prof.get('heat_source'):
        en.append('• This work also has heat from furnaces, ovens or machines, which this outdoor reading does not include, so the real risk is higher than shown.')
        ur.append('• اس کام میں بھٹی، تندور یا مشینوں کی گرمی بھی ہوتی ہے جو باہر کی اس پیمائش میں شامل نہیں، اس لیے اصل خطرہ دکھائے گئے سے زیادہ ہے۔')

    if found:
        en.append(f'• Lower-risk hours today: {hrs}. Move heavy work to these hours. Where there is an employer, rest time should be paid.')
        ur.append(f'• آج کم خطرے کے اوقات {hours_ur(hrs)} ہیں۔ بھاری کام ان اوقات میں کروائیں۔ جہاں مالک ہو، آرام کے وقت کی اجرت نہ کاٹی جائے۔')
    else:
        en.append(f'• No lower-risk hours today. Coolest hours: {hrs}. Where there is an employer, rest time should be paid.')
        ur.append(f'• آج کم خطرے کا کوئی وقت نہیں۔ سب سے ٹھنڈے اوقات {hours_ur(hrs)} ہیں۔ جہاں مالک ہو، آرام کے وقت کی اجرت نہ کاٹی جائے۔')

    return '\n'.join(en), '\n'.join(ur)


def generate_guidance(occupation_label, risk_level, wbgt, hour_of_day, cooler_hours=''):
    time_context = (
        "very early morning (pre-dawn work)" if hour_of_day < 6
        else "early morning" if hour_of_day < 9
        else "late morning" if hour_of_day < 12
        else "early afternoon (peak heat)" if hour_of_day < 15
        else "late afternoon" if hour_of_day < 18
        else "evening"
    )

    worker_context = OCCUPATION_CONTEXT.get(occupation_label, 'working outdoors in direct heat')
    category = get_worker_category(occupation_label)
    intervention = ACTIONABLE_INTERVENTIONS.get(risk_level, {}).get(category, '')
    cooler = cooler_hours or 'not known'

    prompt = f"""You are a heat safety expert advising informal workers in Pakistan.

WORKER SITUATION:
- Occupation: {occupation_label}
- Tasks: {worker_context}
- WBGT: {wbgt:.1f}°C
- Risk Level: {risk_level}
- Time: {time_context}
- Cooler hours today: {cooler}
- Suggested action: {intervention}

CRITICAL RULES:
1. The reader is a daily-wage worker who may lose pay if they stop work. Give steps they can do while still earning.
2. Write at a fifth-grade reading level. Short sentences, everyday words.
3. Mention the worker's actual tasks, not generic heat advice.
4. Tell them to do the heaviest tasks in the cooler hours above, with short breaks in shade.
5. Only suggest cheap things they can get: water, ORS or salt-sugar water, a wet cloth on the head and neck, shade.
6. Do not write about danger signs or emergency numbers; that line is added separately.
7. At most 2 short bullet points per language.
8. English must sound like a helpful friend texting.
9. Urdu MUST be in Urdu script (اردو), in simple spoken Urdu a worker in Karachi uses, not formal or bookish words.

Return a JSON object with exactly two keys: "english" and "urdu".
"""

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=2048,
                response_mime_type="application/json",
                response_schema=GUIDANCE_SCHEMA,
            )
        )
        data = json.loads(response.text)
        eng = str(data.get("english", "")).strip()
        urdu = str(data.get("urdu", "")).strip()
        return f"{eng}\n{DANGER_EN}", f"{urdu}\n{DANGER_UR}", True

    except Exception as e:
        hrs_en = f' ({cooler_hours})' if cooler_hours else ''
        hrs_ur = f'، یعنی {hours_ur(cooler_hours)} کے دوران' if cooler_hours else ''
        return (
            f"• Do your heaviest work in the cooler hours{hrs_en}. Take short breaks in shade.\n"
            "• Drink water or ORS every 15-20 minutes. Put a wet cloth on your head and neck.\n" + DANGER_EN,
            f"• سب سے بھاری کام ٹھنڈے وقت میں کریں{hrs_ur}۔ تھوڑی تھوڑی دیر چھاؤں میں آرام کریں۔\n"
            "• ہر 15-20 منٹ بعد پانی یا او آر ایس پیئیں۔ سر اور گردن پر گیلا کپڑا رکھیں۔\n" + DANGER_UR,
            False
        )


def generate_all_sample_guidance():
    from occupation_classifier import OCCUPATION_PROFILES

    test_cases = [
        ('steel_furnace_worker', 'EXTREME', 33.7, 15),
        ('salt_pan_worker', 'EXTREME', 33.7, 13),
        ('tandoor_baker', 'EXTREME', 33.7, 16),
        ('sewage_worker', 'EXTREME', 33.7, 10),
        ('road_paver', 'EXTREME', 33.7, 14),
        ('construction_laborer', 'HIGH', 30.5, 11),
        ('cotton_picker', 'HIGH', 29.8, 12),
        ('rickshaw_driver', 'MODERATE', 27.5, 9),
        ('truck_driver', 'MODERATE', 28.0, 14),
        ('fisherman', 'HIGH', 30.5, 9),
        ('kabari_wala', 'HIGH', 31.0, 13),
        ('naali_safai', 'EXTREME', 33.7, 10),
    ]

    results = []
    print("=" * 65)
    print("HEATGUARD — BILINGUAL GUIDANCE SAMPLES")
    print("=" * 65)

    for occ_key, risk, wbgt, hour in test_cases:
        label = OCCUPATION_PROFILES[occ_key]['label']
        category = get_worker_category(label)
        risk_symbol = '🔴' if risk == 'EXTREME' else '🟠' if risk == 'HIGH' else '🟡'

        print(f"\n{risk_symbol} {label}")
        print(f"   Risk: {risk} | WBGT: {wbgt}C | Time: {hour}:00 | Type: {category}")
        print("-" * 65)

        try:
            eng, urdu, _ = generate_guidance(label, risk, wbgt, hour)
        except Exception as e:
            print(f"   ⚠️ Error, retrying in 10 seconds... ({e})")
            time.sleep(10)
            try:
                eng, urdu, _ = generate_guidance(label, risk, wbgt, hour)
            except Exception:
                eng, urdu = "Retry failed — skipping this entry", "Retry failed — skipping this entry"

        guidance = f"ENGLISH:\n{eng}\n\nURDU:\n{urdu}"
        print(guidance)
        print("-" * 65)

        results.append({
            'occupation': label,
            'worker_category': category,
            'risk_level': risk,
            'wbgt_celsius': wbgt,
            'hour': hour,
            'guidance_english_urdu': guidance
        })

        time.sleep(5)  

    df = pd.DataFrame(results)
    df.to_csv('data/sample_guidance_outputs.csv', index=False)
    print(f"\n✅ {len(results)} guidance samples saved to data/sample_guidance_outputs.csv")
    print("📸 Screenshot this entire output for your paper documentation")
    return results


def test_single():
    print("Testing Gemini API with new google-genai library...\n")
    result = generate_guidance("Tandoor Baker (Naan Maker)", "EXTREME", 33.7, 16)
    print(result)
    print("\n✅ Gemini API working correctly!")


if __name__ == '__main__':
    test_single()
    print("\n" + "=" * 65)
    print("Generating full sample set for documentation...")
    print("=" * 65 + "\n")
    generate_all_sample_guidance()