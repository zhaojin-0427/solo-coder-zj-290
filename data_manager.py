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
        elif cycle_day <= ovulation_day - 2:
            current_phase = '卵泡期'
            mood_mod = 0.5
            energy_mod = 0.5
            appetite_mod = 0
            sleep_mod = -0.2
            phase_symptoms = []
            phase_interventions = ['运动']
        elif cycle_day <= ovulation_day + 2:
            current_phase = '排卵期'
            mood_mod = 1.2
            energy_mod = 1.5
            appetite_mod = -0.3
            sleep_mod = -0.5
            phase_symptoms = ['乳房胀痛']
            phase_interventions = []
        elif cycle_day <= cycle_length - 7:
            current_phase = '黄体期'
            mood_mod = 0.3
            energy_mod = 0.2
            appetite_mod = 0.5
            sleep_mod = 0.1
            phase_symptoms = []
            phase_interventions = ['饮食调整']
        else:
            current_phase = '经前期'
            mood_mod = -1.8
            energy_mod = -1.0
            appetite_mod = 1.2
            sleep_mod = 0.8
            phase_symptoms = ['头痛', '焦虑', '失眠', '乳房胀痛']
            phase_interventions = ['冥想', '早睡', '热敷']

        is_stress = date.date() in stress_dates
        if is_stress:
            mood_mod -= 1.5
            energy_mod -= 0.8
            sleep_mod -= 1.0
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
            'interventions': ','.join(interventions_sel)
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

    mask = df['date'] == record_date
    if mask.any():
        idx = df.index[mask][0]
        for key, value in record.items():
            df.loc[idx, key] = value
    else:
        new_row = pd.DataFrame([record])
        df = pd.concat([df, new_row], ignore_index=True)

    df = df.sort_values('date').reset_index(drop=True)
    df.to_csv(DATA_FILE, index=False, encoding='utf-8-sig')
    return df


def get_data():
    return pd.read_csv(DATA_FILE, parse_dates=['date'])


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

    last_period_start = df_sorted[df_sorted['phase'] == '月经期']['date'].max()
    last_period_start = df_sorted[
        (df_sorted['phase'] == '月经期') &
        (df_sorted['date'] == last_period_start)
    ]['date'].min()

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

    summary = {
        'total_records': len(df),
        'avg_mood': round(df['mood_score'].mean(), 2),
        'avg_energy': round(df['energy_level'].mean(), 2),
        'avg_sleep': round(df['sleep_hours'].mean(), 2),
        'avg_appetite': round(df['appetite'].mean(), 2),
        'patterns': patterns,
        'predictions': predictions,
        'symptom_analysis': symptom_analysis
    }

    return summary


def filter_data(df, cycle_length_range=None, seasons=None, stress_only=False):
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
