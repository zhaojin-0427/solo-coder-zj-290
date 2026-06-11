import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

DATA_FILE = 'health_data.csv'

PHASE_OPTIONS = [
    '月经期',
    '卵泡期',
    '排卵期',
    '黄体期',
    '经前期',
    '未知'
]

MOOD_OPTIONS = [
    '非常低落',
    '低落',
    '一般',
    '良好',
    '愉快',
    '兴奋'
]

ENERGY_OPTIONS = [
    '极度疲惫',
    '疲惫',
    '一般',
    '充沛',
    '精力旺盛'
]

APPETITE_OPTIONS = [
    '极差',
    '较差',
    '正常',
    '较好',
    '极佳'
]

SYMPTOM_OPTIONS = [
    '腹痛',
    '头痛',
    '乳房胀痛',
    '焦虑',
    '失眠',
    '腰酸'
]

INTERVENTION_OPTIONS = [
    '热敷',
    '运动',
    '止痛药',
    '冥想',
    '早睡',
    '饮食调整'
]

ALCOHOL_OPTIONS = ['无', '少量', '中量', '大量']
ALCOHOL_SCORE = {'无': 0, '少量': 1, '中量': 2, '大量': 3}

MEDICATION_OPTIONS = [
    '无',
    '止痛药',
    '避孕药',
    '抗抑郁药',
    '安眠药',
    '抗过敏药',
    '其他'
]

SOCIAL_OPTIONS = [
    '无社交',
    '轻度',
    '中度',
    '高强度',
    '过度社交'
]
SOCIAL_SCORE = {'无社交': 0, '轻度': 1, '中度': 2, '高强度': 3, '过度社交': 4}

LIFESTYLE_FIELDS = [
    'caffeine_cups',
    'exercise_minutes',
    'alcohol',
    'medication',
    'screen_hours',
    'social_intensity'
]


def init_data():
    if not os.path.exists(DATA_FILE):
        df = generate_mock_data()
        df.to_csv(DATA_FILE, index=False, encoding='utf-8-sig')
    return pd.read_csv(DATA_FILE, parse_dates=['date'])


def generate_mock_data():
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=180)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')

    cycle_length = 28
    period_length = 5
    ovulation_day = 14

    data = []
    cycle_day = 1
    current_phase = '月经期'

    base_mood = 3
    base_energy = 3
    base_appetite = 3
    base_sleep = 7.5

    stress_dates = set()
    for i in range(15):
        stress_date = start_date + timedelta(days=np.random.randint(0, 180))
        stress_dates.add(stress_date)

    for date in dates:
        if cycle_day <= period_length:
            current_phase = '月经期'
            mood_mod = -1.5
            energy_mod = -1.2
            appetite_mod = 0.3
            sleep_mod = 0.5
            phase_symptoms = ['腹痛', '腰酸']
            phase_interventions = ['热敷', '止痛药']
            caffeine_base = 1.5
            exercise_base = 10
            alcohol_base = '无'
            medication_base = '止痛药'
            screen_base = 5.5
            social_base = '轻度'
        elif cycle_day <= ovulation_day - 2:
            current_phase = '卵泡期'
            mood_mod = 0.5
            energy_mod = 0.5
            appetite_mod = 0
            sleep_mod = -0.2
            phase_symptoms = []
            phase_interventions = ['运动']
            caffeine_base = 2
            exercise_base = 45
            alcohol_base = '少量'
            medication_base = '无'
            screen_base = 6
            social_base = '中度'
        elif cycle_day <= ovulation_day + 2:
            current_phase = '排卵期'
            mood_mod = 1.2
            energy_mod = 1.5
            appetite_mod = -0.3
            sleep_mod = -0.5
            phase_symptoms = ['乳房胀痛']
            phase_interventions = []
            caffeine_base = 2.5
            exercise_base = 60
            alcohol_base = '少量'
            medication_base = '无'
            screen_base = 5
            social_base = '高强度'
        elif cycle_day <= cycle_length - 7:
            current_phase = '黄体期'
            mood_mod = 0.3
            energy_mod = 0.2
            appetite_mod = 0.5
            sleep_mod = 0.1
            phase_symptoms = []
            phase_interventions = ['饮食调整']
            caffeine_base = 2
            exercise_base = 40
            alcohol_base = '无'
            medication_base = '无'
            screen_base = 6.5
            social_base = '中度'
        else:
            current_phase = '经前期'
            mood_mod = -1.8
            energy_mod = -1.0
            appetite_mod = 1.2
            sleep_mod = 0.8
            phase_symptoms = ['头痛', '焦虑', '失眠', '乳房胀痛']
            phase_interventions = ['冥想', '早睡', '热敷']
            caffeine_base = 3.5
            exercise_base = 15
            alcohol_base = '中量'
            medication_base = '安眠药'
            screen_base = 8
            social_base = '无社交'

        is_stress = date.date() in stress_dates
        if is_stress:
            mood_mod -= 1.5
            energy_mod -= 0.8
            sleep_mod -= 1.0
            caffeine_base += 1.5
            exercise_base = max(0, exercise_base - 20)
            screen_base += 2
            social_base = '无社交'
            if '焦虑' not in phase_symptoms:
                phase_symptoms.append('焦虑')
            if '失眠' not in phase_symptoms:
                phase_symptoms.append('失眠')
            if '冥想' not in phase_interventions:
                phase_interventions.append('冥想')

        mood_score = np.clip(base_mood + mood_mod + np.random.normal(0, 0.5), 0, 5)
        energy_score = np.clip(base_energy + energy_mod + np.random.normal(0, 0.4), 0, 4)
        appetite_score = np.clip(base_appetite + appetite_mod + np.random.normal(0, 0.4), 0, 4)
        sleep_hours = np.clip(base_sleep + sleep_mod + np.random.normal(0, 0.8), 3, 12)

        caffeine_cups = np.clip(np.round(caffeine_base + np.random.normal(0, 0.8), 1), 0, 8)
        exercise_minutes = np.clip(int(exercise_base + np.random.normal(0, 15)), 0, 180)

        alcohol_rand = np.random.random()
        if alcohol_base == '无':
            alcohol = '无' if alcohol_rand < 0.85 else ('少量' if alcohol_rand < 0.95 else '中量')
        elif alcohol_base == '少量':
            if alcohol_rand < 0.6:
                alcohol = '少量'
            elif alcohol_rand < 0.85:
                alcohol = '无'
            else:
                alcohol = '中量'
        elif alcohol_base == '中量':
            if alcohol_rand < 0.5:
                alcohol = '中量'
            elif alcohol_rand < 0.8:
                alcohol = '少量'
            elif alcohol_rand < 0.95:
                alcohol = '无'
            else:
                alcohol = '大量'
        else:
            alcohol = '大量'

        medication = medication_base
        if np.random.random() < 0.15 and medication == '无':
            medication = np.random.choice(['止痛药', '抗过敏药', '其他'])

        screen_hours = np.clip(np.round(screen_base + np.random.normal(0, 1.5), 1), 0, 16)

        social_rand = np.random.random()
        if social_base == '无社交':
            social_intensity = '无社交' if social_rand < 0.7 else '轻度'
        elif social_base == '轻度':
            if social_rand < 0.5:
                social_intensity = '轻度'
            elif social_rand < 0.8:
                social_intensity = '中度'
            else:
                social_intensity = '无社交'
        elif social_base == '中度':
            if social_rand < 0.5:
                social_intensity = '中度'
            elif social_rand < 0.75:
                social_intensity = '轻度'
            elif social_rand < 0.9:
                social_intensity = '高强度'
            else:
                social_intensity = '无社交'
        elif social_base == '高强度':
            if social_rand < 0.55:
                social_intensity = '高强度'
            elif social_rand < 0.8:
                social_intensity = '中度'
            elif social_rand < 0.95:
                social_intensity = '过度社交'
            else:
                social_intensity = '轻度'
        else:
            social_intensity = '过度社交'

        season = get_season(date)

        symptoms_sel = [s for s in phase_symptoms if np.random.random() < 0.7]
        interventions_sel = [i for i in phase_interventions if np.random.random() < 0.6]

        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'phase': current_phase,
            'mood_score': round(mood_score, 1),
            'mood_label': MOOD_OPTIONS[int(round(mood_score))],
            'energy_level': round(energy_score, 1),
            'energy_label': ENERGY_OPTIONS[int(round(energy_score))],
            'appetite': round(appetite_score, 1),
            'appetite_label': APPETITE_OPTIONS[int(round(appetite_score))],
            'sleep_hours': round(sleep_hours, 1),
            'stress_event': is_stress,
            'season': season,
            'cycle_day': cycle_day,
            'cycle_length': cycle_length,
            'symptoms': ','.join(symptoms_sel),
            'interventions': ','.join(interventions_sel),
            'caffeine_cups': caffeine_cups,
            'exercise_minutes': exercise_minutes,
            'alcohol': alcohol,
            'medication': medication,
            'screen_hours': screen_hours,
            'social_intensity': social_intensity
        })

        cycle_day += 1
        if cycle_day > cycle_length:
            cycle_day = 1
            cycle_length = int(np.clip(28 + np.random.normal(0, 2), 21, 35))

    return pd.DataFrame(data)


def get_season(date):
    month = date.month
    if month in [3, 4, 5]:
        return '春季'
    elif month in [6, 7, 8]:
        return '夏季'
    elif month in [9, 10, 11]:
        return '秋季'
    else:
        return '冬季'


def save_record(record):
    df = pd.read_csv(DATA_FILE, parse_dates=['date'])
    record_date = pd.to_datetime(record['date'])

    for col in LIFESTYLE_FIELDS:
        if col not in df.columns:
            df[col] = '' if col in ['alcohol', 'medication', 'social_intensity'] else 0

    mask = df['date'] == record_date
    if mask.any():
        idx = df.index[mask][0]
        for key, value in record.items():
            df.loc[idx, key] = value
    else:
        record_copy = dict(record)
        record_copy['date'] = record_date
        new_row = pd.DataFrame([record_copy])
        df = pd.concat([df, new_row], ignore_index=True)

    df = df.sort_values('date').reset_index(drop=True)
    df.to_csv(DATA_FILE, index=False, encoding='utf-8-sig')
    return df


def get_data():
    df = pd.read_csv(DATA_FILE, parse_dates=['date'])
    for col in LIFESTYLE_FIELDS:
        if col not in df.columns:
            if col in ['alcohol', 'medication', 'social_intensity']:
                df[col] = '无' if col != 'medication' else '无'
            else:
                df[col] = 0
    return df


def detect_patterns(df):
    patterns = {}

    phase_mood = df.groupby('phase')['mood_score'].mean().sort_values(ascending=False)
    patterns['mood_by_phase'] = phase_mood.to_dict()

    if len(phase_mood) > 0:
        patterns['lowest_mood_phase'] = phase_mood.idxmin()
        patterns['highest_mood_phase'] = phase_mood.idxmax()
    else:
        patterns['lowest_mood_phase'] = '暂无数据'
        patterns['highest_mood_phase'] = '暂无数据'

    phase_energy = df.groupby('phase')['energy_level'].mean().sort_values(ascending=False)
    patterns['energy_by_phase'] = phase_energy.to_dict()
    if len(phase_energy) > 0:
        patterns['highest_energy_phase'] = phase_energy.idxmax()
    else:
        patterns['highest_energy_phase'] = '暂无数据'

    pms_mood = df[df['phase'] == '经前期']['mood_score'].mean()
    overall_mood = df['mood_score'].mean()
    if pd.isna(pms_mood) or pd.isna(overall_mood):
        patterns['pms_mood_drop'] = None
    else:
        patterns['pms_mood_drop'] = round(overall_mood - pms_mood, 2)

    ovulation_energy = df[df['phase'] == '排卵期']['energy_level'].mean()
    overall_energy = df['energy_level'].mean()
    if pd.isna(ovulation_energy) or pd.isna(overall_energy):
        patterns['ovulation_energy_boost'] = None
    else:
        patterns['ovulation_energy_boost'] = round(ovulation_energy - overall_energy, 2)

    stress_mood = df[df['stress_event'] == True]['mood_score'].mean()
    no_stress_mood = df[df['stress_event'] == False]['mood_score'].mean()
    if pd.isna(stress_mood) or pd.isna(no_stress_mood):
        patterns['stress_impact'] = None
    else:
        patterns['stress_impact'] = round(no_stress_mood - stress_mood, 2)

    return patterns


def predict_next_cycle(df):
    df_sorted = df.sort_values('date').reset_index(drop=True)

    cycle_lengths = []
    current_cycle_start = None

    for i, row in df_sorted.iterrows():
        if row['phase'] == '月经期' and (i == 0 or df_sorted.iloc[i-1]['phase'] != '月经期'):
            if current_cycle_start is not None:
                cycle_lengths.append((df_sorted.iloc[i-1]['date'] - current_cycle_start).days + 1)
            current_cycle_start = row['date']

    if not cycle_lengths:
        cycle_lengths = [28]

    avg_cycle = int(np.mean(cycle_lengths))

    last_period_dates = df_sorted[df_sorted['phase'] == '月经期']['date']
    if len(last_period_dates) == 0 or pd.isna(last_period_dates.max()):
        last_period_start = pd.Timestamp(datetime.now().date()) - timedelta(days=14)
    else:
        last_period_max = last_period_dates.max()
        last_period_start = df_sorted[
            (df_sorted['phase'] == '月经期') &
            (df_sorted['date'] == last_period_max)
        ]['date'].min()
        if pd.isna(last_period_start):
            last_period_start = pd.Timestamp(datetime.now().date()) - timedelta(days=14)

    next_period_start = last_period_start + timedelta(days=avg_cycle)
    next_period_end = next_period_start + timedelta(days=5)

    next_ovulation = next_period_start + timedelta(days=14)
    pms_start = next_period_start - timedelta(days=7)

    predictions = {
        'avg_cycle_length': avg_cycle,
        'next_period_start': next_period_start.strftime('%Y-%m-%d'),
        'next_period_end': next_period_end.strftime('%Y-%m-%d'),
        'next_ovulation': next_ovulation.strftime('%Y-%m-%d'),
        'pms_start': pms_start.strftime('%Y-%m-%d'),
        'high_risk_days': []
    }

    lifestyle_patterns = detect_lifestyle_triggers(df)
    risk_reminders = []
    for trigger in lifestyle_patterns.get('high_risk_triggers', [])[:3]:
        phase = trigger.get('phase', '')
        if phase == '经前期':
            risk_reminders.append({
                'window': f"{pms_start.strftime('%Y-%m-%d')} ~ {next_period_start.strftime('%Y-%m-%d')}",
                'phase': '经前期',
                'warning': trigger.get('insight', '注意生活方式调整')
            })
        elif phase == '月经期':
            risk_reminders.append({
                'window': f"{next_period_start.strftime('%Y-%m-%d')} ~ {next_period_end.strftime('%Y-%m-%d')}",
                'phase': '月经期',
                'warning': trigger.get('insight', '注意休息与保暖')
            })
    predictions['lifestyle_risk_reminders'] = risk_reminders

    for i in range(30):
        check_date = pd.Timestamp(datetime.now().date()) + timedelta(days=i)
        cycle_day = ((check_date - last_period_start).days % avg_cycle) + 1

        mood_pred = 3.0
        energy_pred = 3.0
        risk_level = '低'

        if cycle_day <= 5:
            phase = '月经期'
            mood_pred = 1.5
            energy_pred = 1.8
            risk_level = '中'
        elif cycle_day <= 12:
            phase = '卵泡期'
            mood_pred = 3.5
            energy_pred = 3.5
            risk_level = '低'
        elif cycle_day <= 16:
            phase = '排卵期'
            mood_pred = 4.2
            energy_pred = 4.5
            risk_level = '低'
        elif cycle_day <= 21:
            phase = '黄体期'
            mood_pred = 3.3
            energy_pred = 3.2
            risk_level = '低'
        else:
            phase = '经前期'
            mood_pred = 1.2
            energy_pred = 2.0
            risk_level = '高'

        predictions['high_risk_days'].append({
            'date': check_date.strftime('%Y-%m-%d'),
            'phase': phase,
            'mood_prediction': round(mood_pred, 1),
            'energy_prediction': round(energy_pred, 1),
            'risk_level': risk_level
        })

    return predictions


def generate_health_summary(df):
    patterns = detect_patterns(df)
    predictions = predict_next_cycle(df)
    symptom_analysis = get_symptom_analysis(df)
    lifestyle_analysis = get_lifestyle_analysis(df)

    summary = {
        'total_records': len(df),
        'avg_mood': round(df['mood_score'].mean(), 2),
        'avg_energy': round(df['energy_level'].mean(), 2),
        'avg_sleep': round(df['sleep_hours'].mean(), 2),
        'avg_appetite': round(df['appetite'].mean(), 2),
        'avg_caffeine': round(df['caffeine_cups'].mean(), 2) if 'caffeine_cups' in df.columns else 0,
        'avg_exercise': round(df['exercise_minutes'].mean(), 1) if 'exercise_minutes' in df.columns else 0,
        'avg_screen': round(df['screen_hours'].mean(), 2) if 'screen_hours' in df.columns else 0,
        'patterns': patterns,
        'predictions': predictions,
        'symptom_analysis': symptom_analysis,
        'lifestyle_analysis': lifestyle_analysis
    }

    return summary


def filter_data(df, cycle_length_range=None, seasons=None, stress_only=False,
                symptoms=None, caffeine_range=None, exercise_range=None,
                alcohol_options=None, medication_options=None,
                screen_range=None, social_options=None, phases=None):
    filtered = df.copy()

    if cycle_length_range:
        mask = (
            (filtered['cycle_length'] >= cycle_length_range[0]) &
            (filtered['cycle_length'] <= cycle_length_range[1])
        )
        filtered = filtered.loc[mask].copy()

    if seasons:
        filtered = filtered.loc[filtered['season'].isin(seasons)].copy()

    if stress_only:
        filtered = filtered.loc[filtered['stress_event'] == True].copy()

    if phases:
        filtered = filtered.loc[filtered['phase'].isin(phases)].copy()

    if symptoms:
        filtered = filtered[filtered['symptoms'].apply(
            lambda x: any(s in parse_list_field(x) for s in symptoms)
        )].copy()

    if caffeine_range and 'caffeine_cups' in filtered.columns:
        mask = (
            (filtered['caffeine_cups'] >= caffeine_range[0]) &
            (filtered['caffeine_cups'] <= caffeine_range[1])
        )
        filtered = filtered.loc[mask].copy()

    if exercise_range and 'exercise_minutes' in filtered.columns:
        mask = (
            (filtered['exercise_minutes'] >= exercise_range[0]) &
            (filtered['exercise_minutes'] <= exercise_range[1])
        )
        filtered = filtered.loc[mask].copy()

    if alcohol_options and 'alcohol' in filtered.columns:
        filtered = filtered.loc[filtered['alcohol'].isin(alcohol_options)].copy()

    if medication_options and 'medication' in filtered.columns:
        filtered = filtered.loc[filtered['medication'].isin(medication_options)].copy()

    if screen_range and 'screen_hours' in filtered.columns:
        mask = (
            (filtered['screen_hours'] >= screen_range[0]) &
            (filtered['screen_hours'] <= screen_range[1])
        )
        filtered = filtered.loc[mask].copy()

    if social_options and 'social_intensity' in filtered.columns:
        filtered = filtered.loc[filtered['social_intensity'].isin(social_options)].copy()

    return filtered.copy()


def parse_list_field(value):
    if pd.isna(value) or value == '':
        return []
    if isinstance(value, list):
        return value
    return [s.strip() for s in str(value).split(',') if s.strip()]


def get_symptom_frequency(df):
    symptom_counts = {}
    for _, row in df.iterrows():
        symptoms = parse_list_field(row.get('symptoms', ''))
        for s in symptoms:
            symptom_counts[s] = symptom_counts.get(s, 0) + 1
    return symptom_counts


def get_symptom_by_phase(df):
    phase_symptom_counts = {}
    for phase in PHASE_OPTIONS:
        phase_symptom_counts[phase] = {}
        for s in SYMPTOM_OPTIONS:
            phase_symptom_counts[phase][s] = 0

    for _, row in df.iterrows():
        phase = row.get('phase', '未知')
        symptoms = parse_list_field(row.get('symptoms', ''))
        if phase not in phase_symptom_counts:
            phase_symptom_counts[phase] = {}
        for s in symptoms:
            if s not in phase_symptom_counts[phase]:
                phase_symptom_counts[phase][s] = 0
            phase_symptom_counts[phase][s] += 1

    return phase_symptom_counts


def get_intervention_effectiveness(df):
    intervention_stats = {}
    for intervention in INTERVENTION_OPTIONS:
        intervention_stats[intervention] = {
            'count': 0,
            'mood_with': [],
            'energy_with': [],
            'mood_without': [],
            'energy_without': []
        }

    for _, row in df.iterrows():
        interventions = parse_list_field(row.get('interventions', ''))
        mood = row.get('mood_score')
        energy = row.get('energy_level')

        for intervention in INTERVENTION_OPTIONS:
            if intervention in interventions:
                intervention_stats[intervention]['count'] += 1
                if pd.notna(mood):
                    intervention_stats[intervention]['mood_with'].append(mood)
                if pd.notna(energy):
                    intervention_stats[intervention]['energy_with'].append(energy)
            else:
                if pd.notna(mood):
                    intervention_stats[intervention]['mood_without'].append(mood)
                if pd.notna(energy):
                    intervention_stats[intervention]['energy_without'].append(energy)

    effectiveness = {}
    for intervention, stats in intervention_stats.items():
        if stats['count'] >= 1:
            mood_with = np.mean(stats['mood_with']) if stats['mood_with'] else None
            mood_without = np.mean(stats['mood_without']) if stats['mood_without'] else None
            energy_with = np.mean(stats['energy_with']) if stats['energy_with'] else None
            energy_without = np.mean(stats['energy_without']) if stats['energy_without'] else None

            mood_improve = round(mood_with - mood_without, 2) if (mood_with is not None and mood_without is not None) else None
            energy_improve = round(energy_with - energy_without, 2) if (energy_with is not None and energy_without is not None) else None

            effectiveness[intervention] = {
                'count': stats['count'],
                'mood_with': round(mood_with, 2) if mood_with else None,
                'mood_without': round(mood_without, 2) if mood_without else None,
                'energy_with': round(energy_with, 2) if energy_with else None,
                'energy_without': round(energy_without, 2) if energy_without else None,
                'mood_improve': mood_improve,
                'energy_improve': energy_improve,
                'overall_score': round((mood_improve or 0) + (energy_improve or 0), 2)
            }

    return effectiveness


def get_high_freq_symptom_phases(df):
    phase_symptom = get_symptom_by_phase(df)
    result = []

    for phase, symptoms in phase_symptom.items():
        if phase == '未知':
            continue
        phase_df = df[df['phase'] == phase]
        phase_days = len(phase_df)
        if phase_days == 0:
            continue
        for symptom, count in symptoms.items():
            if count > 0:
                freq = round(count / phase_days, 3)
                result.append({
                    'phase': phase,
                    'symptom': symptom,
                    'count': count,
                    'phase_days': phase_days,
                    'frequency': freq
                })

    result.sort(key=lambda x: x['frequency'], reverse=True)
    return result


def get_symptom_analysis(df):
    patterns = detect_patterns(df)

    symptom_freq = get_symptom_frequency(df)
    sorted_symptoms = sorted(symptom_freq.items(), key=lambda x: x[1], reverse=True)

    most_common_symptom = sorted_symptoms[0][0] if sorted_symptoms else None

    phase_symptoms = get_high_freq_symptom_phases(df)
    high_freq_phases = [x for x in phase_symptoms if x['frequency'] >= 0.3][:5]

    effectiveness = get_intervention_effectiveness(df)
    sorted_interventions = sorted(
        effectiveness.items(),
        key=lambda x: x[1]['overall_score'],
        reverse=True
    )
    most_effective = sorted_interventions[0] if sorted_interventions else None

    predictions = predict_next_cycle(df)
    next_cycle_symptom_windows = []
    if high_freq_phases:
        next_cycle_symptom_windows = [
            f"{hp['phase']}（{hp['symptom']}高发，频率{int(hp['frequency']*100)}%）"
            for hp in high_freq_phases[:3]
        ]

    return {
        'symptom_frequency': symptom_freq,
        'most_common_symptom': most_common_symptom,
        'high_freq_symptom_phases': high_freq_phases,
        'most_effective_intervention': most_effective,
        'intervention_effectiveness': effectiveness,
        'next_cycle_symptom_windows': next_cycle_symptom_windows
    }


def get_lifestyle_correlation_matrix(df):
    numeric_fields = ['mood_score', 'energy_level', 'sleep_hours', 'appetite']
    lifestyle_numeric = ['caffeine_cups', 'exercise_minutes', 'screen_hours']

    df_copy = df.copy()
    assign_dict = {}
    if 'alcohol' in df_copy.columns:
        assign_dict['alcohol_score'] = df_copy['alcohol'].map(ALCOHOL_SCORE).fillna(0)
        numeric_fields.append('alcohol_score')
    if 'social_intensity' in df_copy.columns:
        assign_dict['social_score'] = df_copy['social_intensity'].map(SOCIAL_SCORE).fillna(0)
        numeric_fields.append('social_score')
    if assign_dict:
        df_copy = df_copy.assign(**assign_dict)

    for f in lifestyle_numeric:
        if f in df_copy.columns:
            numeric_fields.append(f)

    available_fields = [f for f in numeric_fields if f in df_copy.columns]
    if len(available_fields) < 2:
        return [], {}

    corr_df = df_copy[available_fields].apply(pd.to_numeric, errors='coerce')
    corr_matrix = corr_df.corr()

    labels_map = {
        'mood_score': '情绪评分',
        'energy_level': '体力等级',
        'sleep_hours': '睡眠时长',
        'appetite': '食欲指数',
        'caffeine_cups': '咖啡因(杯)',
        'exercise_minutes': '运动(分钟)',
        'alcohol_score': '饮酒量',
        'screen_hours': '屏幕时长',
        'social_score': '社交强度'
    }
    labels = [labels_map.get(f, f) for f in available_fields]

    return labels, corr_matrix.values.tolist()


def get_lifestyle_phase_distribution(df):
    result = {}
    phases = [p for p in PHASE_OPTIONS if p != '未知']

    for phase in phases:
        phase_df = df[df['phase'] == phase]
        if len(phase_df) == 0:
            continue
        result[phase] = {
            'avg_caffeine': round(phase_df['caffeine_cups'].mean(), 2) if 'caffeine_cups' in phase_df.columns else 0,
            'avg_exercise': round(phase_df['exercise_minutes'].mean(), 1) if 'exercise_minutes' in phase_df.columns else 0,
            'avg_screen': round(phase_df['screen_hours'].mean(), 2) if 'screen_hours' in phase_df.columns else 0,
            'avg_sleep': round(phase_df['sleep_hours'].mean(), 2),
            'alcohol_dist': phase_df['alcohol'].value_counts().to_dict() if 'alcohol' in phase_df.columns else {},
            'social_dist': phase_df['social_intensity'].value_counts().to_dict() if 'social_intensity' in phase_df.columns else {},
            'medication_dist': phase_df['medication'].value_counts().to_dict() if 'medication' in phase_df.columns else {},
            'sample_count': len(phase_df)
        }
    return result


def detect_lifestyle_triggers(df):
    triggers = []

    if 'caffeine_cups' not in df.columns:
        return {'high_risk_triggers': [], 'positive_patterns': [], 'adjustment_windows': []}

    phases = [p for p in PHASE_OPTIONS if p != '未知']

    for phase in phases:
        phase_df = df[df['phase'] == phase]
        if len(phase_df) < 5:
            continue

        caffeine_median = phase_df['caffeine_cups'].median()
        sleep_median = phase_df['sleep_hours'].median()
        exercise_median = phase_df['exercise_minutes'].median() if 'exercise_minutes' in phase_df.columns else 0
        screen_median = phase_df['screen_hours'].median() if 'screen_hours' in phase_df.columns else 4

        high_caf = phase_df[phase_df['caffeine_cups'] > caffeine_median]
        low_caf = phase_df[phase_df['caffeine_cups'] <= caffeine_median]
        if len(high_caf) > 2 and len(low_caf) > 2:
            mood_diff = high_caf['mood_score'].mean() - low_caf['mood_score'].mean()
            if mood_diff < -0.5:
                triggers.append({
                    'phase': phase,
                    'type': '高风险',
                    'factor': '高咖啡因摄入',
                    'threshold': f'> {caffeine_median:.1f}杯',
                    'impact': '情绪',
                    'impact_value': round(mood_diff, 2),
                    'severity': '高' if mood_diff < -1 else '中',
                    'insight': f'{phase}咖啡因超过{caffeine_median:.1f}杯时，情绪显著降低{abs(mood_diff):.2f}分'
                })

        low_sleep = phase_df[phase_df['sleep_hours'] < sleep_median]
        high_sleep = phase_df[phase_df['sleep_hours'] >= sleep_median]
        if len(low_sleep) > 2 and len(high_sleep) > 2:
            mood_diff = low_sleep['mood_score'].mean() - high_sleep['mood_score'].mean()
            energy_diff = low_sleep['energy_level'].mean() - high_sleep['energy_level'].mean()
            if mood_diff < -0.5 or energy_diff < -0.5:
                triggers.append({
                    'phase': phase,
                    'type': '高风险',
                    'factor': '睡眠不足',
                    'threshold': f'< {sleep_median:.1f}小时',
                    'impact': '情绪+体力' if (mood_diff < -0.5 and energy_diff < -0.5) else ('情绪' if mood_diff < -0.5 else '体力'),
                    'impact_value': round(min(mood_diff, energy_diff), 2),
                    'severity': '高' if (mood_diff < -1 or energy_diff < -1) else '中',
                    'insight': f'{phase}睡眠低于{sleep_median:.1f}小时时，{"情绪下降"+f"{abs(mood_diff):.2f}"+"分" if mood_diff<-0.5 else ""}{"、" if (mood_diff<-0.5 and energy_diff<-0.5) else ""}{"体力下降"+f"{abs(energy_diff):.2f}"+"级" if energy_diff<-0.5 else ""}'
                })

        if phase == '经前期':
            high_caf_low_sleep = phase_df[
                (phase_df['caffeine_cups'] > caffeine_median) &
                (phase_df['sleep_hours'] < sleep_median)
            ]
            other = phase_df[~(
                (phase_df['caffeine_cups'] > caffeine_median) &
                (phase_df['sleep_hours'] < sleep_median)
            )]
            if len(high_caf_low_sleep) > 1 and len(other) > 1:
                mood_diff = high_caf_low_sleep['mood_score'].mean() - other['mood_score'].mean()
                if mood_diff < -0.8:
                    triggers.append({
                        'phase': phase,
                        'type': '复合高风险',
                        'factor': '高咖啡因+低睡眠',
                        'threshold': f'咖啡因>{caffeine_median:.1f}杯且睡眠<{sleep_median:.1f}h',
                        'impact': '情绪低落',
                        'impact_value': round(mood_diff, 2),
                        'severity': '高',
                        'insight': f'{phase}高咖啡因({caffeine_median:.1f}杯以上)+低睡眠({sleep_median:.1f}小时以下)更易情绪低落，平均低{abs(mood_diff):.2f}分'
                    })

        if phase == '排卵期':
            high_exercise = phase_df[phase_df['exercise_minutes'] > exercise_median]
            low_exercise = phase_df[phase_df['exercise_minutes'] <= exercise_median]
            if len(high_exercise) > 2 and len(low_exercise) > 2:
                energy_diff = high_exercise['energy_level'].mean() - low_exercise['energy_level'].mean()
                if energy_diff > 0.5:
                    triggers.append({
                        'phase': phase,
                        'type': '正向规律',
                        'factor': '运动',
                        'threshold': f'> {exercise_median:.0f}分钟',
                        'impact': '体力提升',
                        'impact_value': round(energy_diff, 2),
                        'severity': '正向',
                        'insight': f'{phase}运动超过{exercise_median:.0f}分钟后，体力提升更明显，平均高{energy_diff:.2f}级'
                    })

        high_screen = phase_df[phase_df['screen_hours'] > screen_median]
        low_screen = phase_df[phase_df['screen_hours'] <= screen_median]
        if len(high_screen) > 2 and len(low_screen) > 2:
            mood_diff = high_screen['mood_score'].mean() - low_screen['mood_score'].mean()
            sleep_diff = high_screen['sleep_hours'].mean() - low_screen['sleep_hours'].mean()
            if mood_diff < -0.5 or sleep_diff < -0.5:
                triggers.append({
                    'phase': phase,
                    'type': '高风险',
                    'factor': '过度屏幕使用',
                    'threshold': f'> {screen_median:.1f}小时',
                    'impact': '情绪/睡眠',
                    'impact_value': round(min(mood_diff, sleep_diff), 2),
                    'severity': '中',
                    'insight': f'{phase}屏幕时长超过{screen_median:.1f}小时，{"情绪降低"+f"{abs(mood_diff):.2f}"+"分" if mood_diff<-0.5 else ""}{"、" if (mood_diff<-0.5 and sleep_diff<-0.5) else ""}{"睡眠减少"+f"{abs(sleep_diff):.2f}"+"小时" if sleep_diff<-0.5 else ""}'
                })

        if 'alcohol' in phase_df.columns and phase_df['alcohol'].nunique() > 1:
            drinking = phase_df[phase_df['alcohol'].isin(['中量', '大量'])]
            no_drinking = phase_df[~phase_df['alcohol'].isin(['中量', '大量'])]
            if len(drinking) > 1 and len(no_drinking) > 1:
                mood_diff = drinking['mood_score'].mean() - no_drinking['mood_score'].mean()
                sleep_diff = drinking['sleep_hours'].mean() - no_drinking['sleep_hours'].mean()
                next_day_mood_diff = None
                if len(drinking) > 0:
                    drink_dates = drinking['date'].values
                    next_dates = [d + np.timedelta64(1, 'D') for d in drink_dates]
                    next_day_df = phase_df[phase_df['date'].isin(next_dates)]
                    other_next_day = phase_df[~phase_df['date'].isin(next_dates)]
                    if len(next_day_df) > 0 and len(other_next_day) > 0:
                        next_day_mood_diff = next_day_df['mood_score'].mean() - other_next_day['mood_score'].mean()
                if mood_diff < -0.3 or sleep_diff < -0.5 or (next_day_mood_diff is not None and next_day_mood_diff < -0.5):
                    triggers.append({
                        'phase': phase,
                        'type': '高风险',
                        'factor': '饮酒',
                        'threshold': '中量/大量',
                        'impact': '情绪/次日状态',
                        'impact_value': round(min([x for x in [mood_diff, sleep_diff, next_day_mood_diff if next_day_mood_diff else 0] if x is not None]), 2),
                        'severity': '高' if (next_day_mood_diff is not None and next_day_mood_diff < -1) else '中',
                        'insight': f'{phase}中量以上饮酒{"导致当日情绪下降" + f"{abs(mood_diff):.2f}" + "分" if mood_diff<-0.3 else ""}{"、睡眠减少"+f"{abs(sleep_diff):.2f}"+"小时" if sleep_diff<-0.5 else ""}{"、次日情绪再降"+f"{abs(next_day_mood_diff):.2f}"+"分" if (next_day_mood_diff is not None and next_day_mood_diff<-0.5) else ""}'
                    })

        if phase in ['经前期', '月经期'] and 'social_intensity' in phase_df.columns:
            low_social = phase_df[phase_df['social_intensity'].isin(['无社交'])]
            high_social = phase_df[phase_df['social_intensity'].isin(['高强度', '过度社交'])]
            mid_social = phase_df[phase_df['social_intensity'].isin(['轻度', '中度'])]
            if len(mid_social) > 2 and (len(low_social) > 1 or len(high_social) > 1):
                base_mood = mid_social['mood_score'].mean()
                if len(low_social) > 1:
                    low_diff = low_social['mood_score'].mean() - base_mood
                    if low_diff < -0.5:
                        triggers.append({
                            'phase': phase,
                            'type': '高风险',
                            'factor': '缺乏社交',
                            'threshold': '无社交',
                            'impact': '情绪低落',
                            'impact_value': round(low_diff, 2),
                            'severity': '中',
                            'insight': f'{phase}完全无社交时，情绪比轻度/中度社交时低{abs(low_diff):.2f}分'
                        })
                if len(high_social) > 1:
                    high_diff = high_social['mood_score'].mean() - base_mood
                    if high_diff < -0.5:
                        triggers.append({
                            'phase': phase,
                            'type': '高风险',
                            'factor': '过度社交',
                            'threshold': '高强度/过度',
                            'impact': '情绪耗竭',
                            'impact_value': round(high_diff, 2),
                            'severity': '中',
                            'insight': f'{phase}过度社交反而让情绪比适度社交时低{abs(high_diff):.2f}分，易耗竭'
                        })

    high_risk = [t for t in triggers if t['type'] in ['高风险', '复合高风险']]
    positive = [t for t in triggers if t['type'] == '正向规律']
    high_risk.sort(key=lambda x: abs(x['impact_value']), reverse=True)

    adjustment_windows = []
    for t in high_risk[:5]:
        adjustment_windows.append({
            'phase': t['phase'],
            'factor': t['factor'],
            'suggestion': t['insight'].split('时，')[0] + '时建议调整' + t['factor'].replace('高', '减少').replace('不足', '增加').replace('过度', '减少').replace('缺乏', '适度增加'),
            'threshold': t['threshold'],
            'impact': t['impact']
        })

    return {
        'high_risk_triggers': high_risk,
        'positive_patterns': positive,
        'adjustment_windows': adjustment_windows
    }


def get_lifestyle_analysis(df):
    labels, corr_matrix = get_lifestyle_correlation_matrix(df)
    phase_dist = get_lifestyle_phase_distribution(df)
    triggers = detect_lifestyle_triggers(df)

    avg_caffeine = round(df['caffeine_cups'].mean(), 2) if 'caffeine_cups' in df.columns else 0
    avg_exercise = round(df['exercise_minutes'].mean(), 1) if 'exercise_minutes' in df.columns else 0
    avg_screen = round(df['screen_hours'].mean(), 2) if 'screen_hours' in df.columns else 0

    alcohol_dist = df['alcohol'].value_counts().to_dict() if 'alcohol' in df.columns else {}
    medication_dist = df['medication'].value_counts().to_dict() if 'medication' in df.columns else {}
    social_dist = df['social_intensity'].value_counts().to_dict() if 'social_intensity' in df.columns else {}

    return {
        'correlation_labels': labels,
        'correlation_matrix': corr_matrix,
        'phase_distribution': phase_dist,
        'triggers': triggers,
        'summary': {
            'avg_caffeine': avg_caffeine,
            'avg_exercise': avg_exercise,
            'avg_screen': avg_screen,
            'alcohol_dist': alcohol_dist,
            'medication_dist': medication_dist,
            'social_dist': social_dist
        }
    }
