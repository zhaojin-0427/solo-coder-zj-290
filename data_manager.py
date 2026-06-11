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

BLEEDING_OPTIONS = ['无', '少量', '正常', '偏多', '大量']
BLEEDING_SCORE = {'无': 0, '少量': 1, '正常': 2, '偏多': 3, '大量': 4}

PAIN_LEVEL_OPTIONS = ['无痛', '轻微', '中度', '重度', '剧烈']
PAIN_SCORE = {'无痛': 0, '轻微': 1, '中度': 2, '重度': 3, '剧烈': 4}

ANOMALY_FIELDS = [
    'bleeding_level',
    'pain_level',
    'period_prolonged',
    'has_clots',
    'painkiller_ineffective'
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

        if current_phase == '月经期':
            bleeding_rand = np.random.random()
            if bleeding_rand < 0.15:
                bleeding_level = '少量'
            elif bleeding_rand < 0.7:
                bleeding_level = '正常'
            elif bleeding_rand < 0.9:
                bleeding_level = '偏多'
            else:
                bleeding_level = '大量'

            pain_rand = np.random.random()
            if pain_rand < 0.1:
                pain_level = '无痛'
            elif pain_rand < 0.4:
                pain_level = '轻微'
            elif pain_rand < 0.75:
                pain_level = '中度'
            elif pain_rand < 0.95:
                pain_level = '重度'
            else:
                pain_level = '剧烈'

            period_prolonged = cycle_day > 7 and cycle_day <= period_length + 2 and np.random.random() < 0.2
            has_clots = np.random.random() < 0.25
            painkiller_ineffective = pain_level in ['重度', '剧烈'] and '止痛药' in interventions_sel and np.random.random() < 0.4
        else:
            bleeding_level = '无'
            pain_level = '无痛'
            period_prolonged = False
            has_clots = False
            painkiller_ineffective = False

        if is_stress and current_phase == '月经期':
            if np.random.random() < 0.3:
                pain_level = '重度' if pain_level in ['无痛', '轻微', '中度'] else pain_level
            if np.random.random() < 0.25:
                bleeding_level = '偏多' if bleeding_level in ['少量', '正常'] else bleeding_level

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
            'social_intensity': social_intensity,
            'bleeding_level': bleeding_level,
            'pain_level': pain_level,
            'period_prolonged': period_prolonged,
            'has_clots': has_clots,
            'painkiller_ineffective': painkiller_ineffective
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

    for col in ANOMALY_FIELDS:
        if col not in df.columns:
            if col in ['bleeding_level', 'pain_level']:
                df[col] = '无' if col == 'bleeding_level' else '无痛'
            else:
                df[col] = False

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
    for col in ANOMALY_FIELDS:
        if col not in df.columns:
            if col == 'bleeding_level':
                df[col] = '无'
            elif col == 'pain_level':
                df[col] = '无痛'
            else:
                df[col] = False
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
    anomaly_result = detect_cycle_anomalies(df)
    anomaly_stats = get_anomaly_statistics(anomaly_result)
    medical_reminders = get_medical_reminders(anomaly_result, df)
    next_cycle_risk = predict_next_cycle_anomaly_risk(anomaly_result, df)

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
        'lifestyle_analysis': lifestyle_analysis,
        'anomaly_result': anomaly_result,
        'anomaly_statistics': anomaly_stats,
        'medical_reminders': medical_reminders,
        'next_cycle_anomaly_risk': next_cycle_risk
    }

    return summary


def filter_data(df, cycle_length_range=None, seasons=None, stress_only=False,
                symptoms=None, caffeine_range=None, exercise_range=None,
                alcohol_options=None, medication_options=None,
                screen_range=None, social_options=None, phases=None,
                bleeding_levels=None, pain_levels=None, risk_levels=None,
                has_clots_only=False, painkiller_ineffective_only=False):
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

    if bleeding_levels and 'bleeding_level' in filtered.columns:
        filtered = filtered.loc[filtered['bleeding_level'].isin(bleeding_levels)].copy()

    if pain_levels and 'pain_level' in filtered.columns:
        filtered = filtered.loc[filtered['pain_level'].isin(pain_levels)].copy()

    if has_clots_only and 'has_clots' in filtered.columns:
        filtered = filtered.loc[filtered['has_clots'] == True].copy()

    if painkiller_ineffective_only and 'painkiller_ineffective' in filtered.columns:
        filtered = filtered.loc[filtered['painkiller_ineffective'] == True].copy()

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


def get_cycles_info(df):
    df_sorted = df.sort_values('date').reset_index(drop=True)
    cycles = []
    current_cycle = None

    for i, row in df_sorted.iterrows():
        if row['phase'] == '月经期':
            if current_cycle is None or (i > 0 and df_sorted.iloc[i-1]['phase'] != '月经期'):
                if current_cycle is not None:
                    cycles.append(current_cycle)
                current_cycle = {
                    'start_date': row['date'],
                    'end_date': row['date'],
                    'period_days': [row['date']],
                    'all_days': [row['date']],
                    'period_length': 1,
                    'cycle_length': None,
                    'avg_mood': row['mood_score'],
                    'avg_energy': row['energy_level'],
                    'avg_sleep': row['sleep_hours'],
                    'max_pain': row.get('pain_level', '无痛'),
                    'max_bleeding': row.get('bleeding_level', '无'),
                    'has_clots': bool(row.get('has_clots', False)),
                    'has_prolonged': bool(row.get('period_prolonged', False)),
                    'painkiller_ineffective_days': 1 if row.get('painkiller_ineffective', False) else 0,
                    'stress_days': 1 if row.get('stress_event', False) else 0,
                    'low_mood_days': 1 if row['mood_score'] <= 1.5 else 0,
                    'high_pain_days': 1 if PAIN_SCORE.get(row.get('pain_level', '无痛'), 0) >= 3 else 0,
                    'insomnia_days': 1 if '失眠' in parse_list_field(row.get('symptoms', '')) else 0,
                    'anomalies': []
                }
            else:
                current_cycle['end_date'] = row['date']
                current_cycle['period_days'].append(row['date'])
                current_cycle['all_days'].append(row['date'])
                current_cycle['period_length'] += 1
                current_cycle['avg_mood'] = (current_cycle['avg_mood'] * (len(current_cycle['all_days']) - 1) + row['mood_score']) / len(current_cycle['all_days'])
                current_cycle['avg_energy'] = (current_cycle['avg_energy'] * (len(current_cycle['all_days']) - 1) + row['energy_level']) / len(current_cycle['all_days'])
                current_cycle['avg_sleep'] = (current_cycle['avg_sleep'] * (len(current_cycle['all_days']) - 1) + row['sleep_hours']) / len(current_cycle['all_days'])
                if PAIN_SCORE.get(row.get('pain_level', '无痛'), 0) > PAIN_SCORE.get(current_cycle['max_pain'], 0):
                    current_cycle['max_pain'] = row.get('pain_level', '无痛')
                if BLEEDING_SCORE.get(row.get('bleeding_level', '无'), 0) > BLEEDING_SCORE.get(current_cycle['max_bleeding'], 0):
                    current_cycle['max_bleeding'] = row.get('bleeding_level', '无')
                if row.get('has_clots', False):
                    current_cycle['has_clots'] = True
                if row.get('period_prolonged', False):
                    current_cycle['has_prolonged'] = True
                if row.get('painkiller_ineffective', False):
                    current_cycle['painkiller_ineffective_days'] += 1
                if row.get('stress_event', False):
                    current_cycle['stress_days'] += 1
                if row['mood_score'] <= 1.5:
                    current_cycle['low_mood_days'] += 1
                if PAIN_SCORE.get(row.get('pain_level', '无痛'), 0) >= 3:
                    current_cycle['high_pain_days'] += 1
                if '失眠' in parse_list_field(row.get('symptoms', '')):
                    current_cycle['insomnia_days'] += 1
        elif current_cycle is not None:
            current_cycle['all_days'].append(row['date'])
            current_cycle['avg_mood'] = (current_cycle['avg_mood'] * (len(current_cycle['all_days']) - 1) + row['mood_score']) / len(current_cycle['all_days'])
            current_cycle['avg_energy'] = (current_cycle['avg_energy'] * (len(current_cycle['all_days']) - 1) + row['energy_level']) / len(current_cycle['all_days'])
            current_cycle['avg_sleep'] = (current_cycle['avg_sleep'] * (len(current_cycle['all_days']) - 1) + row['sleep_hours']) / len(current_cycle['all_days'])
            if row.get('stress_event', False):
                current_cycle['stress_days'] += 1
            if row['mood_score'] <= 1.5:
                current_cycle['low_mood_days'] += 1
            if '失眠' in parse_list_field(row.get('symptoms', '')):
                current_cycle['insomnia_days'] += 1

    if current_cycle is not None:
        cycles.append(current_cycle)

    for i in range(len(cycles)):
        if i < len(cycles) - 1:
            cycles[i]['cycle_length'] = len(cycles[i]['all_days'])
        else:
            cycles[i]['cycle_length'] = len(cycles[i]['all_days']) if len(cycles[i]['all_days']) > 5 else None

    return cycles


def detect_cycle_anomalies(df):
    cycles = get_cycles_info(df)
    anomaly_events = []
    risk_patterns = []

    if not cycles:
        return {'cycles': cycles, 'anomaly_events': anomaly_events, 'risk_patterns': risk_patterns}

    cycle_lengths = [c['cycle_length'] for c in cycles if c['cycle_length'] is not None]
    period_lengths = [c['period_length'] for c in cycles]

    avg_cycle_length = np.mean(cycle_lengths) if cycle_lengths else 28
    avg_period_length = np.mean(period_lengths) if period_lengths else 5

    for cycle in cycles:
        cycle_anomalies = []
        cycle_date_str = cycle['start_date'].strftime('%Y-%m-%d') if hasattr(cycle['start_date'], 'strftime') else str(cycle['start_date'])

        if cycle['cycle_length'] is not None:
            if cycle['cycle_length'] < 21:
                anomaly = {
                    'type': '周期过短',
                    'severity': '高' if cycle['cycle_length'] < 18 else '中',
                    'description': f"周期仅 {cycle['cycle_length']} 天（正常21-35天）",
                    'date': cycle_date_str,
                    'value': cycle['cycle_length']
                }
                cycle_anomalies.append(anomaly)
                anomaly_events.append(anomaly)
            elif cycle['cycle_length'] > 35:
                anomaly = {
                    'type': '周期过长',
                    'severity': '高' if cycle['cycle_length'] > 42 else '中',
                    'description': f"周期长达 {cycle['cycle_length']} 天（正常21-35天）",
                    'date': cycle_date_str,
                    'value': cycle['cycle_length']
                }
                cycle_anomalies.append(anomaly)
                anomaly_events.append(anomaly)

        if cycle['period_length'] > 8:
            anomaly = {
                'type': '经期持续时间异常延长',
                'severity': '高' if cycle['period_length'] > 10 else '中',
                'description': f"经期长达 {cycle['period_length']} 天（正常3-8天）",
                'date': cycle_date_str,
                'value': cycle['period_length']
            }
            cycle_anomalies.append(anomaly)
            anomaly_events.append(anomaly)
        elif cycle['period_length'] < 2:
            anomaly = {
                'type': '经期过短',
                'severity': '中',
                'description': f"经期仅 {cycle['period_length']} 天（正常3-8天）",
                'date': cycle_date_str,
                'value': cycle['period_length']
            }
            cycle_anomalies.append(anomaly)
            anomaly_events.append(anomaly)

        if cycle['has_clots']:
            anomaly = {
                'type': '出现血块',
                'severity': '中',
                'description': '本周期出现血块，建议关注出血量和血块大小',
                'date': cycle_date_str,
                'value': None
            }
            cycle_anomalies.append(anomaly)
            anomaly_events.append(anomaly)

        if cycle['max_bleeding'] in ['偏多', '大量']:
            anomaly = {
                'type': '出血量异常',
                'severity': '高' if cycle['max_bleeding'] == '大量' else '中',
                'description': f"最高出血量为「{cycle['max_bleeding']}」",
                'date': cycle_date_str,
                'value': cycle['max_bleeding']
            }
            cycle_anomalies.append(anomaly)
            anomaly_events.append(anomaly)

        if PAIN_SCORE.get(cycle['max_pain'], 0) >= 3:
            anomaly = {
                'type': '疼痛等级异常',
                'severity': '高' if cycle['max_pain'] == '剧烈' else '中',
                'description': f"最高疼痛等级为「{cycle['max_pain']}」",
                'date': cycle_date_str,
                'value': cycle['max_pain']
            }
            cycle_anomalies.append(anomaly)
            anomaly_events.append(anomaly)

        if cycle['painkiller_ineffective_days'] >= 1:
            anomaly = {
                'type': '止痛药无效',
                'severity': '高',
                'description': f"服用止痛药后仍有 {cycle['painkiller_ineffective_days']} 天无缓解",
                'date': cycle_date_str,
                'value': cycle['painkiller_ineffective_days']
            }
            cycle_anomalies.append(anomaly)
            anomaly_events.append(anomaly)

        if cycle['low_mood_days'] >= 3 and cycle['high_pain_days'] >= 2:
            pattern = {
                'type': '低情绪叠加高疼痛',
                'severity': '高',
                'description': f"低情绪({cycle['low_mood_days']}天)与高疼痛({cycle['high_pain_days']}天)同时出现",
                'date': cycle_date_str,
                'observation_window': '持续观察情绪-疼痛联动变化'
            }
            risk_patterns.append(pattern)
            anomaly_events.append(pattern)

        if cycle['insomnia_days'] >= 3 and cycle['stress_days'] >= 2:
            pattern = {
                'type': '频繁失眠叠加高压力',
                'severity': '高',
                'description': f"失眠({cycle['insomnia_days']}天)与压力事件({cycle['stress_days']}天)同时出现",
                'date': cycle_date_str,
                'observation_window': '关注睡眠质量和压力管理'
            }
            risk_patterns.append(pattern)
            anomaly_events.append(pattern)

        cycle['anomalies'] = cycle_anomalies
        cycle['risk_level'] = '高' if any(a['severity'] == '高' for a in cycle_anomalies) else ('中' if any(a['severity'] == '中' for a in cycle_anomalies) else '低')

    anomaly_events.sort(key=lambda x: x['date'], reverse=True)

    return {
        'cycles': cycles,
        'anomaly_events': anomaly_events,
        'risk_patterns': risk_patterns,
        'avg_cycle_length': round(avg_cycle_length, 1),
        'avg_period_length': round(avg_period_length, 1)
    }


def get_anomaly_statistics(anomaly_result):
    cycles = anomaly_result.get('cycles', [])
    events = anomaly_result.get('anomaly_events', [])

    total_cycles = len(cycles)
    abnormal_cycles = [c for c in cycles if c['risk_level'] in ['高', '中']]
    high_risk_cycles = [c for c in cycles if c['risk_level'] == '高']
    normal_cycles = [c for c in cycles if c['risk_level'] == '低']

    type_counts = {}
    for e in events:
        t = e['type']
        type_counts[t] = type_counts.get(t, 0) + 1

    return {
        'total_cycles': total_cycles,
        'abnormal_cycle_count': len(abnormal_cycles),
        'abnormal_cycle_ratio': round(len(abnormal_cycles) / total_cycles * 100, 1) if total_cycles > 0 else 0,
        'high_risk_count': len(high_risk_cycles),
        'high_risk_ratio': round(len(high_risk_cycles) / total_cycles * 100, 1) if total_cycles > 0 else 0,
        'normal_cycle_count': len(normal_cycles),
        'type_distribution': type_counts,
        'avg_cycle_length': anomaly_result.get('avg_cycle_length', 0),
        'avg_period_length': anomaly_result.get('avg_period_length', 0)
    }


def get_medical_reminders(anomaly_result, df):
    reminders = []
    cycles = anomaly_result.get('cycles', [])
    events = anomaly_result.get('anomaly_events', [])

    if not cycles:
        return reminders

    recent_cycles = cycles[-3:] if len(cycles) >= 3 else cycles

    consecutive_high = 0
    for c in reversed(cycles):
        if c['risk_level'] == '高':
            consecutive_high += 1
        else:
            break

    if consecutive_high >= 2:
        reminders.append({
            'priority': '紧急',
            'icon': 'fa-ambulance',
            'color': 'danger',
            'title': f'连续{consecutive_high}个周期高风险',
            'description': '建议尽快就医进行妇科检查，排查子宫内膜异位症、子宫肌瘤等问题',
            'action': '预约妇科门诊'
        })

    heavy_bleeding_count = sum(1 for e in events if e['type'] == '出血量异常' and e.get('value') == '大量')
    if heavy_bleeding_count >= 2:
        reminders.append({
            'priority': '高',
            'icon': 'fa-tint',
            'color': 'danger',
            'title': f'反复大量出血（{heavy_bleeding_count}次）',
            'description': '可能存在内分泌失调或器质性病变，建议检查激素水平和B超',
            'action': '检查血常规+B超'
        })

    painkiller_fail_count = sum(1 for e in events if e['type'] == '止痛药无效')
    if painkiller_fail_count >= 2:
        reminders.append({
            'priority': '高',
            'icon': 'fa-pills',
            'color': 'warning',
            'title': f'止痛药多次无效（{painkiller_fail_count}次）',
            'description': '可能存在继发性痛经，建议排查病因并调整用药方案',
            'action': '咨询医生调整镇痛方案'
        })

    prolonged_count = sum(1 for e in events if e['type'] == '经期持续时间异常延长')
    if prolonged_count >= 1:
        reminders.append({
            'priority': '中',
            'icon': 'fa-clock',
            'color': 'warning',
            'title': f'经期延长（{prolonged_count}次）',
            'description': '经期超过8天可能提示黄体功能异常或其他妇科问题',
            'action': '观察并记录下次经期持续时间'
        })

    cycle_irregular = 0
    for c in cycles:
        if c['cycle_length'] is not None and (c['cycle_length'] < 21 or c['cycle_length'] > 35):
            cycle_irregular += 1
    if cycle_irregular >= 2:
        reminders.append({
            'priority': '中',
            'icon': 'fa-calendar-times',
            'color': 'warning',
            'title': f'周期不规律（{cycle_irregular}次）',
            'description': '周期长度波动较大，建议记录基础体温并评估激素水平',
            'action': '记录基础体温，必要时检查性激素六项'
        })

    clot_count = sum(1 for e in events if e['type'] == '出现血块')
    if clot_count >= 3:
        reminders.append({
            'priority': '中',
            'icon': 'fa-droplet',
            'color': 'warning',
            'title': f'频繁出现血块（{clot_count}次）',
            'description': '大块或频繁血块可能与月经量过多相关，建议就医评估',
            'action': '注意血块大小和数量变化'
        })

    low_mood_pain = sum(1 for e in events if e['type'] == '低情绪叠加高疼痛')
    if low_mood_pain >= 1:
        reminders.append({
            'priority': '中',
            'icon': 'fa-heart-broken',
            'color': 'info',
            'title': f'情绪-疼痛联动风险（{low_mood_pain}次）',
            'description': '低情绪与高疼痛同时出现，建议关注心理健康与疼痛管理的协同干预',
            'action': '尝试心理疏导+疼痛管理联合方案'
        })

    insomnia_stress = sum(1 for e in events if e['type'] == '频繁失眠叠加高压力')
    if insomnia_stress >= 1:
        reminders.append({
            'priority': '中',
            'icon': 'fa-moon',
            'color': 'info',
            'title': f'睡眠-压力联动风险（{insomnia_stress}次）',
            'description': '失眠与压力事件并存，建议优先改善睡眠质量和压力管理',
            'action': '建立规律作息，尝试睡前放松练习'
        })

    if not reminders:
        reminders.append({
            'priority': '常规',
            'icon': 'fa-check-circle',
            'color': 'success',
            'title': '周期状况良好',
            'description': '近期未发现显著异常，继续保持健康生活方式和规律记录',
            'action': '建议每年进行一次常规妇科检查'
        })

    return reminders


def predict_next_cycle_anomaly_risk(anomaly_result, df):
    cycles = anomaly_result.get('cycles', [])
    if not cycles:
        return {
            'overall_risk': '低',
            'risk_factors': [],
            'observation_window': '数据不足，建议继续记录',
            'suggestions': ['继续保持规律记录']
        }

    recent_cycles = cycles[-3:] if len(cycles) >= 3 else cycles
    risk_scores = []
    risk_factors = []

    for c in recent_cycles:
        if c['risk_level'] == '高':
            risk_scores.append(3)
        elif c['risk_level'] == '中':
            risk_scores.append(2)
        else:
            risk_scores.append(1)

    avg_risk = np.mean(risk_scores) if risk_scores else 1

    last_cycle = cycles[-1]

    if last_cycle.get('cycle_length') is not None:
        if last_cycle['cycle_length'] < 21 or last_cycle['cycle_length'] > 35:
            risk_factors.append('上周期长度异常')
    if last_cycle['period_length'] > 8:
        risk_factors.append('上周期经期延长')
    if last_cycle['max_bleeding'] in ['偏多', '大量']:
        risk_factors.append('上周期出血量偏多')
    if PAIN_SCORE.get(last_cycle.get('max_pain', '无痛'), 0) >= 3:
        risk_factors.append('上周期疼痛等级较高')
    if last_cycle['has_clots']:
        risk_factors.append('上周期出现血块')
    if last_cycle['painkiller_ineffective_days'] > 0:
        risk_factors.append('上周期止痛药效果不佳')
    if last_cycle['stress_days'] >= 3:
        risk_factors.append('近期压力事件较多')
    if last_cycle['low_mood_days'] >= 3:
        risk_factors.append('近期低情绪天数较多')
    if last_cycle['insomnia_days'] >= 3:
        risk_factors.append('近期失眠频繁')

    if avg_risk >= 2.5 or len(risk_factors) >= 3:
        overall_risk = '高'
    elif avg_risk >= 1.8 or len(risk_factors) >= 1:
        overall_risk = '中'
    else:
        overall_risk = '低'

    suggestions = []
    if overall_risk in ['高', '中']:
        if '上周期出血量偏多' in risk_factors or '上周期疼痛等级较高' in risk_factors:
            suggestions.append('经期前3天开始准备热敷和备用止痛药')
        if '上周期经期延长' in risk_factors:
            suggestions.append('注意观察本次经期持续时间，超过8天及时就医')
        if '近期压力事件较多' in risk_factors or '近期失眠频繁' in risk_factors:
            suggestions.append('优先保证7-8小时睡眠，减少屏幕时间，尝试冥想放松')
        if '近期低情绪天数较多' in risk_factors:
            suggestions.append('经前期增加轻度运动和社交活动，减少咖啡因摄入')
        if '上周期出现血块' in risk_factors:
            suggestions.append('注意保暖，避免生冷食物，观察血块大小变化')
        if overall_risk == '高':
            suggestions.append('建议提前预约妇科检查，携带异常记录与医生沟通')

    if not suggestions:
        suggestions = [
            '保持规律作息，均衡饮食',
            '适度运动，经前期避免高强度运动',
            '注意保暖，经期避免生冷刺激'
        ]

    pred = predict_next_cycle(df)
    observation_window = (
        f"重点观察窗口: {pred.get('pms_start', 'N/A')} ~ {pred.get('next_period_end', 'N/A')}\n"
        f"（经前期+月经期，关注疼痛、出血量、情绪变化）"
    )

    return {
        'overall_risk': overall_risk,
        'risk_score': round(avg_risk, 2),
        'risk_factors': risk_factors,
        'observation_window': observation_window,
        'suggestions': suggestions,
        'predicted_dates': {
            'pms_start': pred.get('pms_start'),
            'next_period_start': pred.get('next_period_start'),
            'next_period_end': pred.get('next_period_end'),
            'next_ovulation': pred.get('next_ovulation')
        }
    }


def get_pain_bleeding_mood_data(df):
    df_sorted = df.sort_values('date').reset_index(drop=True)
    result = []

    for _, row in df_sorted.iterrows():
        pain_score = PAIN_SCORE.get(row.get('pain_level', '无痛'), 0)
        bleeding_score = BLEEDING_SCORE.get(row.get('bleeding_level', '无'), 0)
        result.append({
            'date': row['date'],
            'phase': row['phase'],
            'mood_score': row['mood_score'],
            'pain_score': pain_score,
            'pain_label': row.get('pain_level', '无痛'),
            'bleeding_score': bleeding_score,
            'bleeding_label': row.get('bleeding_level', '无'),
            'stress_event': row.get('stress_event', False),
            'has_clots': bool(row.get('has_clots', False)),
            'painkiller_ineffective': bool(row.get('painkiller_ineffective', False)),
            'symptoms': parse_list_field(row.get('symptoms', ''))
        })

    return pd.DataFrame(result)



KNOWLEDGE_THEMES = [
    '经期护理',
    '情绪管理',
    '症状缓解',
    '生活方式',
    '饮食营养',
    '运动健身',
    '睡眠健康',
    '压力调节',
    '异常识别',
    '就医指南',
    '周期科普',
    '激素知识'
]

KNOWLEDGE_LIFESTYLE_TRIGGERS = [
    '高咖啡因',
    '饮酒',
    '睡眠不足',
    '缺乏运动',
    '过度屏幕',
    '压力过大',
    '饮食不规律',
    '过度社交',
    '缺乏社交'
]

KNOWLEDGE_DATABASE = [
    {
        'id': 'K001',
        'title': '月经期如何科学护理',
        'theme': '经期护理',
        'phases': ['月经期'],
        'symptoms': [],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '月经期是子宫内膜脱落排出的过程，此时宫颈口微张，身体免疫力相对虚弱。建议：1. 注意保暖，尤其是腰腹部保暖，避免接触冷水和生冷食物；2. 保持外阴清洁，勤换卫生巾，建议每3-4小时更换一次；3. 避免剧烈运动和重体力劳动；4. 保证充足休息，避免熬夜；5. 可以适当补充铁质，多吃瘦肉、动物肝脏、红枣等食物。',
        'key_points': ['保暖', '卫生', '休息', '补铁'],
        'source': '中国妇女保健协会'
    },
    {
        'id': 'K002',
        'title': '痛经的分类与缓解方法',
        'theme': '症状缓解',
        'phases': ['月经期'],
        'symptoms': ['腹痛', '腰酸'],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '痛经分为原发性和继发性两种。原发性痛经常见于年轻女性，与前列腺素分泌过多有关。缓解方法：1. 热敷：用热水袋或暖宝宝敷于下腹部，每次15-20分钟；2. 轻柔按摩：顺时针轻轻按摩腹部；3. 适当运动：如散步、瑜伽等轻度运动；4. 饮食调整：喝红糖姜茶，避免咖啡因和酒精；5. 药物缓解：必要时可服用布洛芬等止痛药，但不要空腹服用。如疼痛剧烈影响正常生活，建议就医检查排除继发性痛经的可能。',
        'key_points': ['热敷', '轻度运动', '饮食调整', '药物缓解'],
        'source': '中华医学会妇产科学分会'
    },
    {
        'id': 'K003',
        'title': '经前期综合征（PMS）的自我调节',
        'theme': '情绪管理',
        'phases': ['经前期'],
        'symptoms': ['焦虑', '失眠', '头痛'],
        'lifestyle_triggers': ['高咖啡因', '睡眠不足', '压力过大'],
        'risk_levels': ['中'],
        'content': '经前期综合征通常在月经前7-14天开始出现，包括情绪波动、乳房胀痛、头痛、疲劳、焦虑等。建议：1. 减少咖啡因摄入，避免咖啡、浓茶、巧克力等；2. 保证7-8小时睡眠，建立规律作息；3. 适度有氧运动，如快走、游泳等；4. 补充维生素B6、钙、镁等营养素；5. 练习深呼吸、冥想等放松技巧；6. 记录症状日记，帮助识别触发因素。',
        'key_points': ['减少咖啡因', '规律作息', '适度运动', '放松技巧'],
        'source': '美国妇产科学会（ACOG）'
    },
    {
        'id': 'K004',
        'title': '排卵期的身体变化与受孕知识',
        'theme': '周期科普',
        'phases': ['排卵期'],
        'symptoms': ['乳房胀痛'],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '排卵期通常在下次月经前14天左右，此时雌激素水平达到高峰。身体可能出现：1. 基础体温升高0.3-0.5℃；2. 宫颈粘液增多，透明拉丝状；3. 性欲可能增强；4. 轻微腹痛或乳房胀痛。此时期是受孕的最佳时期，如计划生育可在排卵前后2-3天安排同房。如不计划生育，此时期需特别注意避孕。排卵期精力充沛，适合安排重要工作和运动。',
        'key_points': ['体温升高', '粘液变化', '易孕期'],
        'source': '世界卫生组织'
    },
    {
        'id': 'K005',
        'title': '黄体期的情绪波动应对',
        'theme': '情绪管理',
        'phases': ['黄体期'],
        'symptoms': ['焦虑'],
        'lifestyle_triggers': ['压力过大', '高咖啡因'],
        'risk_levels': [],
        'content': '黄体期孕激素水平升高，可能出现情绪低落、易怒、疲劳等。建议：1. 保持温和的运动，如瑜伽、冥想；2. 多吃富含色氨酸食物，如香蕉、坚果，帮助血清素分泌；3. 避免过度劳累和精神紧张；4. 与家人朋友沟通交流；5. 写情绪日记，了解自己的情绪模式。',
        'key_points': ['温和运动', '饮食调整', '社交支持'],
        'source': '中国心理卫生协会'
    },
    {
        'id': 'K006',
        'title': '高咖啡因摄入对周期的影响',
        'theme': '生活方式',
        'phases': ['经前期', '月经期'],
        'symptoms': ['焦虑', '失眠', '头痛'],
        'lifestyle_triggers': ['高咖啡因'],
        'risk_levels': [],
        'content': '咖啡因会刺激神经系统，可能加重经前期焦虑和失眠症状。研究表明，每日摄入超过200mg以上咖啡因（约2杯咖啡）可能：1. 加重乳房胀痛；2. 增加焦虑和情绪波动；3. 影响睡眠质量；4. 加重经量增多。建议经前期和经期减少咖啡因摄入，改用花草茶、温水等。',
        'key_points': ['200mg阈值', '加重症状', '替代饮品'],
        'source': '国际妇产科学杂志'
    },
    {
        'id': 'K007',
        'title': '经期运动的注意事项',
        'theme': '运动健身',
        'phases': ['月经期'],
        'symptoms': ['腹痛', '腰酸'],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '经期并非完全不能运动，适当的轻度运动反而有助于缓解痛经和改善情绪。适合的运动：1. 散步：20-30分钟轻度运动；2. 瑜伽：轻柔的伸展动作；3. 慢跑：节奏缓慢的；4. 游泳：注意卫生。避免的运动：1. 剧烈运动如快跑、跳跃；2. 腹部发力的运动如平板支撑、卷腹；3. 量多时避免游泳。运动后注意保暖和休息。',
        'key_points': ['轻度运动', '避免剧烈', '注意保暖'],
        'source': '运动医学学会'
    },
    {
        'id': 'K008',
        'title': '睡眠与周期的关系',
        'theme': '睡眠健康',
        'phases': ['经前期', '月经期'],
        'symptoms': ['失眠'],
        'lifestyle_triggers': ['睡眠不足'],
        'risk_levels': [],
        'content': '激素波动会影响睡眠质量。经前期和经期由于激素变化，可能出现失眠或嗜睡。建议：1. 建立规律的睡眠作息，每天同一时间入睡和起床；2. 睡前1小时避免屏幕时间，避免蓝光刺激；3. 保持卧室温度适宜，稍低的环境；4. 睡前可喝温牛奶、泡脚等放松活动；5. 如失眠严重，可尝试冥想或正念。',
        'key_points': ['规律作息', '睡前放松', '避免蓝光'],
        'source': '中国睡眠研究会'
    },
    {
        'id': 'K009',
        'title': '压力对周期的影响',
        'theme': '压力调节',
        'phases': ['经前期', '月经期', '黄体期'],
        'symptoms': ['焦虑', '失眠', '头痛'],
        'lifestyle_triggers': ['压力过大'],
        'risk_levels': ['中', '高'],
        'content': '长期或剧烈压力会干扰下丘脑-垂体-卵巢轴，导致：1. 周期紊乱，提前或推迟；2. 加重经前期症状；3. 影响排卵；4. 降低免疫力。压力管理方法：1. 每日10分钟深呼吸或冥想；2. 规律运动；3. 合理安排工作和休息；4. 学习时间管理，避免过度劳累；5. 寻求社会支持，与朋友家人倾诉。',
        'key_points': ['冥想放松', '规律运动', '社会支持'],
        'source': '世界卫生组织'
    },
    {
        'id': 'K010',
        'title': '经期饮食原则',
        'theme': '饮食营养',
        'phases': ['月经期'],
        'symptoms': ['腹痛'],
        'lifestyle_triggers': ['饮食不规律'],
        'risk_levels': [],
        'content': '经期饮食原则：1. 多吃富含铁：瘦肉、动物肝脏、红枣、菠菜；2. 多吃富含维生素E：坚果、植物油；3. 避免生冷食物如冰淇淋、冷饮；4. 避免辛辣刺激性食物；5. 适量喝温水、红糖姜茶；6. 适量补充镁：帮助缓解肌肉痉挛。',
        'key_points': ['补铁', '避免生冷', '温暖食物'],
        'source': '中国营养学会'
    },
    {
        'id': 'K011',
        'title': '异常出血的识别与就医时机',
        'theme': '异常识别',
        'phases': ['月经期'],
        'symptoms': [],
        'lifestyle_triggers': [],
        'risk_levels': ['高'],
        'content': '需要就医的异常情况：1. 量明显增多，每小时湿透一片卫生巾，持续超过2小时以上；2. 经期超过8天；3. 非经期出血或性交后出血；4. 有大血块（超过硬币大小）；5. 剧烈疼痛止痛药无法缓解；6. 周期紊乱连续3个周期以上出现异常。出现以上情况建议及时就医，进行B超和激素检查。',
        'key_points': ['量多', '经期延长', '非经期出血', '及时就医'],
        'source': '中华医学会妇产科学分会'
    },
    {
        'id': 'K012',
        'title': '经期饮酒的危害',
        'theme': '生活方式',
        'phases': ['经前期', '月经期'],
        'symptoms': ['头痛', '腹痛'],
        'lifestyle_triggers': ['饮酒'],
        'risk_levels': ['中'],
        'content': '经期饮酒会：1. 加重肝脏负担；2. 血管扩张，可能增多，加重腹痛；3. 影响激素代谢，加重情绪波动；4. 影响睡眠质量。建议经期避免饮酒，尤其是冰镇啤酒和白酒。如必须饮酒，可适量红酒不超过50ml。',
        'key_points': ['加重腹痛', '影响激素', '避免饮酒'],
        'source': '中国疾病预防控制中心'
    },
    {
        'id': 'K013',
        'title': '乳房胀痛的缓解方法',
        'theme': '症状缓解',
        'phases': ['经前期', '排卵期', '黄体期'],
        'symptoms': ['乳房胀痛'],
        'lifestyle_triggers': ['高咖啡因'],
        'risk_levels': [],
        'content': '经前期乳房胀痛与激素水平变化有关。缓解方法：1. 穿着支撑性好的内衣，避免过紧；2. 减少咖啡因和盐的摄入；3. 热敷或冷敷（根据个人感受选择）；4. 补充维生素E和B6；5. 轻度运动如扩胸运动；6. 避免熬夜。如胀痛持续不缓解或触及肿块，建议就医检查排除乳腺疾病。',
        'key_points': ['支撑内衣', '减少咖啡因', '热敷/冷敷'],
        'source': '中国抗癌协会'
    },
    {
        'id': 'K014',
        'title': '头痛的类型与应对',
        'theme': '症状缓解',
        'phases': ['经前期', '月经期'],
        'symptoms': ['头痛'],
        'lifestyle_triggers': ['睡眠不足', '压力过大', '高咖啡因'],
        'risk_levels': [],
        'content': '经期相关头痛通常与雌激素下降有关。类型：1. 偏头痛：单侧搏动性疼痛，可能伴有恶心、畏光；2. 紧张性头痛：双侧紧箍感。应对：1. 保持规律作息，避免熬夜；2. 减少咖啡因和酒精；3. 在安静环境休息；4. 适度按摩太阳穴和颈部；5. 必要时服用止痛药，但不要频繁使用。',
        'key_points': ['规律作息', '安静休息', '适度按摩'],
        'source': '国际头痛协会'
    },
    {
        'id': 'K015',
        'title': '卵泡期的健康养护',
        'theme': '经期护理',
        'phases': ['卵泡期'],
        'symptoms': [],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '卵泡期是卵泡发育成熟的阶段，此时雌激素水平逐渐升高。建议：1. 均衡营养，多吃富含蛋白质和维生素的食物；2. 适度运动，帮助卵泡发育；3. 保持良好心态；4. 可以安排重要工作和学习任务；5. 此时新陈代谢旺盛，是减肥和健身的黄金时期。',
        'key_points': ['均衡营养', '适度运动', '黄金时期'],
        'source': '中国妇女保健协会'
    },
    {
        'id': 'K016',
        'title': '激素变化全解析',
        'theme': '激素知识',
        'phases': ['月经期', '卵泡期', '排卵期', '黄体期', '经前期'],
        'symptoms': [],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '周期主要受四种激素调控：1. 促卵泡激素（FSH）：刺激卵泡发育；2. 促黄体生成素（LH）：触发排卵；3. 雌激素：促进子宫内膜增生，影响情绪和皮肤；4. 孕激素：使子宫内膜增厚，为着床准备。激素水平随周期变化，影响情绪、体力、食欲等。了解激素变化有助于更好地管理自己的身体。',
        'key_points': ['FSH', 'LH', '雌激素', '孕激素'],
        'source': '内分泌学会'
    },
    {
        'id': 'K017',
        'title': '失眠的非药物干预',
        'theme': '睡眠健康',
        'phases': ['经前期', '月经期'],
        'symptoms': ['失眠'],
        'lifestyle_triggers': ['睡眠不足', '压力过大', '过度屏幕'],
        'risk_levels': [],
        'content': '经期失眠非药物改善方法：1. 睡前泡脚：40℃左右温水泡脚15-20分钟；2. 冥想：身体扫描冥想，放松全身；3. 薰衣草香薰；4. 喝温牛奶或蜂蜜水；5. 睡前1小时远离电子设备；6. 保持卧室黑暗安静，温度18-22℃。',
        'key_points': ['泡脚', '冥想', '睡前放松'],
        'source': '中国睡眠研究会'
    },
    {
        'id': 'K018',
        'title': '情绪管理实用技巧',
        'theme': '情绪管理',
        'phases': ['经前期', '黄体期', '月经期'],
        'symptoms': ['焦虑'],
        'lifestyle_triggers': ['压力过大'],
        'risk_levels': [],
        'content': '经前期情绪管理：1. 识别情绪征兆，不要压抑；2. 适度运动释放内啡肽；3. 写情绪日记，记录触发因素；4. 深呼吸放松法：4秒吸气，7秒屏息，8秒呼气；5. 渐进式肌肉放松；6. 寻求专业心理咨询，如情绪严重影响生活。',
        'key_points': ['情绪觉察', '运动释放', '放松训练'],
        'source': '中国心理卫生协会'
    },
    {
        'id': 'K019',
        'title': '屏幕时间管理',
        'theme': '生活方式',
        'phases': ['经前期', '月经期'],
        'symptoms': ['失眠', '焦虑'],
        'lifestyle_triggers': ['过度屏幕'],
        'risk_levels': [],
        'content': '过度屏幕时间会：1. 蓝光抑制褪黑素分泌，影响睡眠；2. 增加眼睛疲劳；3. 影响情绪。建议：1. 睡前1小时远离屏幕；2. 使用蓝光滤镜；3. 每使用20分钟，看20英尺外20秒（20-20-20法则）；4. 每天屏幕不超过6小时。',
        'key_points': ['睡前禁屏', '蓝光滤镜', '20-20-20法则'],
        'source': '中国眼科协会'
    },
    {
        'id': 'K020',
        'title': '妇科检查常识',
        'theme': '就医指南',
        'phases': [],
        'symptoms': [],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '定期妇科检查很重要：1. 有性生活后每年一次；2. 检查时间：月经结束后3-7天；3. 检查前24小时避免性生活、阴道冲洗和上药；4. 穿着便于检查的衣物；5. 带上以往检查报告；6. 如实告知医生症状和病史。',
        'key_points': ['每年一次', '月经后检查', '准备事项'],
        'source': '中华医学会妇产科学分会'
    },
    {
        'id': 'K021',
        'title': '量多的饮食调理',
        'theme': '饮食营养',
        'phases': ['月经期'],
        'symptoms': [],
        'lifestyle_triggers': [],
        'risk_levels': ['中'],
        'content': '量多时饮食建议：1. 多吃富含铁的食物：红肉、动物肝脏、血豆腐、深绿色蔬菜；2. 补充维生素C帮助铁吸收：橙子、猕猴桃、西红柿；3. 避免活血食物：红枣、红糖、酒精；4. 避免辛辣刺激性食物；5. 如持续量多超过3个周期，建议就医检查。',
        'key_points': ['补铁', '维生素C', '避免活血'],
        'source': '中国营养学会'
    },
    {
        'id': 'K022',
        'title': '经期与社交的平衡',
        'theme': '生活方式',
        'phases': ['经前期', '月经期'],
        'symptoms': ['焦虑'],
        'lifestyle_triggers': ['过度社交', '缺乏社交'],
        'risk_levels': [],
        'content': '经前期和经期社交注意：1. 避免过度社交导致疲劳；2. 但也不要完全孤立自己，适度社交有助于情绪调节；3. 选择轻松的社交活动；4. 学会说"不"，不勉强自己；5. 独处时可以做自己喜欢的事情。',
        'key_points': ['适度社交', '学会拒绝', '自我关怀'],
        'source': '中国心理卫生协会'
    },
    {
        'id': 'K023',
        'title': '排卵期避孕知识',
        'theme': '周期科普',
        'phases': ['排卵期'],
        'symptoms': [],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '排卵日通常在下次月经前14天左右，排卵期包括排卵日前5天和后4天共10天。避孕方法：1. 避孕套：正确使用有效率98%；2. 短效口服避孕药：需每日服用，有效率99%；3. 宫内节育器：适合已生育女性；4. 安全期避孕：失败率较高，不推荐单独使用。',
        'key_points': ['避孕方法', '有效率'],
        'source': '国家人口计生委科学技术研究所'
    },
    {
        'id': 'K024',
        'title': '腰酸的缓解方法',
        'theme': '症状缓解',
        'phases': ['月经期'],
        'symptoms': ['腰酸'],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '经期腰酸缓解：1. 局部热敷：用热水袋或暖宝宝敷腰部；2. 轻柔按摩：双手搓热后轻轻按揉腰部；3. 避免久站久坐，定时活动；4. 选择软硬适中的床垫；5. 避免穿高跟鞋；6. 补充钙质和镁。',
        'key_points': ['热敷', '适度活动', '合适床垫'],
        'source': '中国康复医学会'
    },
    {
        'id': 'K025',
        'title': '焦虑情绪的自我关怀',
        'theme': '情绪管理',
        'phases': ['经前期', '黄体期'],
        'symptoms': ['焦虑'],
        'lifestyle_triggers': ['压力过大', '睡眠不足'],
        'risk_levels': ['中'],
        'content': '经期焦虑应对：1. 识别焦虑来源，是压力还是激素变化；2. 练习正念冥想；3. 规律运动，每周3-5次，每次30分钟；4. 减少咖啡因和酒精；5. 保持血糖稳定，避免高糖饮食；6. 焦虑严重时寻求专业帮助。',
        'key_points': ['正念冥想', '规律运动', '减少刺激物'],
        'source': '中国心理卫生协会'
    },
    {
        'id': 'K026',
        'title': '经前期饮食调节指南',
        'theme': '饮食营养',
        'phases': ['经前期'],
        'symptoms': ['焦虑', '头痛', '乳房胀痛'],
        'lifestyle_triggers': ['高咖啡因', '饮食不规律'],
        'risk_levels': [],
        'content': '经前期饮食调节非常重要：1. 增加富含色氨酸食物：火鸡、香蕉、燕麦，帮助血清素合成；2. 增加镁摄入：坚果、豆类、绿叶蔬菜，缓解肌肉紧张和情绪波动；3. 增加B族维生素：全谷物、瘦肉，改善情绪；4. 减少精制糖和高盐食物；5. 少食多餐，保持血糖稳定。',
        'key_points': ['色氨酸', '镁', 'B族维生素', '稳定血糖'],
        'source': '中国营养学会'
    },
    {
        'id': 'K027',
        'title': '经期保暖的科学依据',
        'theme': '经期护理',
        'phases': ['月经期'],
        'symptoms': ['腹痛', '腰酸'],
        'lifestyle_triggers': [],
        'risk_levels': [],
        'content': '经期保暖能有效缓解痛经：1. 热敷促进盆腔血液循环，缓解子宫平滑肌痉挛；2. 腰腹部保暖温度建议40-45℃；3. 避免下腹部受凉，不穿露脐装；4. 不吃生冷食物，不喝冷饮；5. 可用暖宝宝、热水袋或泡脚。研究表明，热敷的镇痛效果与布洛芬相当且无副作用。',
        'key_points': ['促进血液循环', '40-45℃', '无副作用镇痛'],
        'source': '中华医学会妇产科学分会'
    },
    {
        'id': 'K028',
        'title': '黄体期饮食与体重管理',
        'theme': '饮食营养',
        'phases': ['黄体期'],
        'symptoms': [],
        'lifestyle_triggers': ['饮食不规律'],
        'risk_levels': [],
        'content': '黄体期孕激素升高，食欲增加，容易水肿。建议：1. 控制碳水化合物摄入，选择低GI食物；2. 增加蛋白质摄入，增强饱腹感；3. 减少盐分摄入，预防水肿；4. 多喝水，促进新陈代谢；5. 适量吃黑巧克力（70%以上可可），缓解情绪低落。',
        'key_points': ['低GI食物', '高蛋白', '控盐', '适量黑巧'],
        'source': '中国营养学会'
    }
]


KNOWLEDGE_USER_DATA_FILE = 'knowledge_user_data.json'


def init_knowledge_user_data():
    import json
    if os.path.exists(KNOWLEDGE_USER_DATA_FILE):
        try:
            with open(KNOWLEDGE_USER_DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {
        'read_ids': [],
        'favorite_ids': [],
        'last_read_date': None
    }


def save_knowledge_user_data(data):
    import json
    with open(KNOWLEDGE_USER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def mark_knowledge_read(knowledge_id):
    data = init_knowledge_user_data()
    if knowledge_id not in data['read_ids']:
        data['read_ids'].append(knowledge_id)
    data['last_read_date'] = datetime.now().strftime('%Y-%m-%d')
    save_knowledge_user_data(data)
    return data


def mark_knowledge_favorite(knowledge_id):
    data = init_knowledge_user_data()
    if knowledge_id in data['favorite_ids']:
        data['favorite_ids'].remove(knowledge_id)
    else:
        data['favorite_ids'].append(knowledge_id)
    save_knowledge_user_data(data)
    return data


def get_knowledge_statistics():
    user_data = init_knowledge_user_data()
    total = len(KNOWLEDGE_DATABASE)
    read_count = len(user_data['read_ids'])
    favorite_count = len(user_data['favorite_ids'])
    coverage = round(read_count / total * 100, 1) if total > 0 else 0
    return {
        'total_knowledge': total,
        'read_count': read_count,
        'favorite_count': favorite_count,
        'coverage_rate': coverage,
        'read_ids': user_data['read_ids'],
        'favorite_ids': user_data['favorite_ids']
    }


def match_knowledge_by_conditions(phase=None, symptoms=None, lifestyle_triggers=None,
                                  risk_level=None, stress_event=False,
                                  theme=None, favorite_only=False):
    matched = []
    user_data = init_knowledge_user_data()

    if favorite_only:
        items = [k for k in KNOWLEDGE_DATABASE if k['id'] in user_data['favorite_ids']]
    else:
        items = KNOWLEDGE_DATABASE[:]

    for k in items:
        score = 0
        match_reasons = []

        if phase and phase in k['phases']:
            score += 3
            match_reasons.append(f'适用于{phase}')

        if symptoms:
            matched_symptoms = [s for s in symptoms if s in k['symptoms']]
            if matched_symptoms:
                score += len(matched_symptoms) * 2
                match_reasons.append(f'相关症状: {", ".join(matched_symptoms)}')

        if lifestyle_triggers:
            matched_triggers = [t for t in lifestyle_triggers if t in k['lifestyle_triggers']]
            if matched_triggers:
                score += len(matched_triggers) * 1.5
                match_reasons.append(f'相关生活方式: {", ".join(matched_triggers)}')

        if risk_level and risk_level in k['risk_levels']:
            score += 2
            match_reasons.append(f'风险等级匹配')

        if stress_event and '压力过大' in k['lifestyle_triggers']:
            score += 1.5
            match_reasons.append('压力事件相关')

        if theme and k['theme'] == theme:
            score += 1

        if score > 0:
            content = k.get('content', '')
            summary = k.get('summary', '') if k.get('summary') else (content[:80] + '...' if len(content) > 80 else content)
            max_score = 3 + (len(symptoms) * 2 if symptoms else 0) + (len(lifestyle_triggers) * 1.5 if lifestyle_triggers else 0) + 2 + 1.5 + 1
            match_pct = round(score / max(max_score, 1) * 100, 0)
            key_points = k.get('key_points', [])
            observation = '、'.join(key_points) if key_points else '建议持续观察症状变化情况'
            when_to_see = k.get('when_to_see_doctor', '如症状持续加重或伴有发热、大量出血等情况，请及时就医')
            care_tip = k.get('care_tip', observation if observation else '注意休息，保持良好生活习惯')

            matched.append({
                **k,
                'duration': k.get('duration', '约3分钟'),
                'summary': summary,
                'observation': observation,
                'when_to_see_doctor': when_to_see,
                'care_tip': care_tip,
                'match_score': round(score, 1),
                'match_percentage': match_pct,
                'match_reasons': match_reasons,
                'is_read': k['id'] in user_data['read_ids'],
                'is_favorite': k['id'] in user_data['favorite_ids']
            })

    matched.sort(key=lambda x: x['match_score'], reverse=True)
    return matched


def get_daily_suggestions(df, today_date=None):
    if today_date is None:
        today_date = datetime.now().date()
    today_str = today_date.strftime('%Y-%m-%d')

    today_record = None
    matched_rows = df[df['date'] == today_str]
    if len(matched_rows) > 0:
        today_record = matched_rows.iloc[0]

    if today_record is None:
        predictions = predict_next_cycle(df)
        today_phase = None
        today_symptoms = []
        today_stress = False
        today_risk = '低'

        today_prediction = None
        for pred in predictions['high_risk_days']:
            if pred['date'] == today_str:
                today_prediction = pred
                break

        if today_prediction:
            today_phase = today_prediction['phase']
            today_risk = today_prediction['risk_level']
    else:
        today_phase = today_record['phase']
        today_symptoms = parse_list_field(today_record.get('symptoms', ''))
        today_stress = bool(today_record.get('stress_event', False))
        today_risk = '低'

    today_lifestyle_triggers = []
    if today_record is not None:
        if float(today_record.get('caffeine_cups', 0)) > 2:
            today_lifestyle_triggers.append('高咖啡因')
        if today_record.get('alcohol') in ['中量', '大量']:
            today_lifestyle_triggers.append('饮酒')
        if float(today_record.get('sleep_hours', 8)) < 6:
            today_lifestyle_triggers.append('睡眠不足')
        if int(today_record.get('exercise_minutes', 30)) == 0:
            today_lifestyle_triggers.append('缺乏运动')
        if float(today_record.get('screen_hours', 4)) > 6:
            today_lifestyle_triggers.append('过度屏幕')

    matched = match_knowledge_by_conditions(
        phase=today_phase,
        symptoms=today_symptoms,
        lifestyle_triggers=today_lifestyle_triggers,
        stress_event=today_stress
    )

    top_suggestions = matched[:3]
    if not top_suggestions:
        fallback = match_knowledge_by_conditions(phase=today_phase)[:3]
        if not fallback:
            fallback = get_all_knowledge()[:3]
        top_suggestions = fallback

    return {
        'today_phase': today_phase,
        'today_symptoms': today_symptoms,
        'today_lifestyle_triggers': today_lifestyle_triggers,
        'today_stress': today_stress,
        'suggestions': top_suggestions,
        'risk_level': today_risk
    }


def get_phase_care_suggestions(phase):
    return match_knowledge_by_conditions(phase=phase)[:5]


def get_symptom_explanation(symptom):
    return match_knowledge_by_conditions(symptoms=[symptom])


def get_knowledge_by_theme(theme):
    user_data = init_knowledge_user_data()
    result = []
    for k in KNOWLEDGE_DATABASE:
        if k['theme'] == theme:
            content = k.get('content', '')
            result.append({
                **k,
                'duration': k.get('duration', '约3分钟'),
                'summary': k.get('summary', '') if k.get('summary') else (content[:80] + '...' if len(content) > 80 else content),
                'observation': '、'.join(k.get('key_points', [])) if k.get('key_points') else '建议持续观察症状变化情况',
                'when_to_see_doctor': k.get('when_to_see_doctor', '如症状持续加重或伴有发热、大量出血等情况，请及时就医'),
                'care_tip': k.get('care_tip', '、'.join(k.get('key_points', [])) if k.get('key_points') else '注意休息，保持良好生活习惯'),
                'is_read': k['id'] in user_data['read_ids'],
                'is_favorite': k['id'] in user_data['favorite_ids']
            })
    return result


def get_all_knowledge():
    user_data = init_knowledge_user_data()
    result = []
    for k in KNOWLEDGE_DATABASE:
        content = k.get('content', '')
        result.append({
            **k,
            'duration': k.get('duration', '约3分钟'),
            'summary': k.get('summary', '') if k.get('summary') else (content[:80] + '...' if len(content) > 80 else content),
            'observation': '、'.join(k.get('key_points', [])) if k.get('key_points') else '建议持续观察症状变化情况',
            'when_to_see_doctor': k.get('when_to_see_doctor', '如症状持续加重或伴有发热、大量出血等情况，请及时就医'),
            'care_tip': k.get('care_tip', '、'.join(k.get('key_points', [])) if k.get('key_points') else '注意休息，保持良好生活习惯'),
            'is_read': k['id'] in user_data['read_ids'],
            'is_favorite': k['id'] in user_data['favorite_ids']
        })
    return result


def get_cycle_knowledge_summary(df):
    predictions = predict_next_cycle(df)
    anomaly_result = detect_cycle_anomalies(df)
    next_cycle_risk = predict_next_cycle_anomaly_risk(anomaly_result, df)

    next_phase_knowledge = []
    for phase in ['经前期', '月经期']:
        phase_knowledge = match_knowledge_by_conditions(phase=phase)[:2]
        next_phase_knowledge.extend(phase_knowledge)

    symptom_analysis = get_symptom_analysis(df)
    top_symptoms = []
    if symptom_analysis.get('high_freq_symptom_phases'):
        top_symptoms = [x['symptom'] for x in symptom_analysis['high_freq_symptom_phases'][:2]]

    symptom_knowledge = []
    for s in top_symptoms:
        sk = match_knowledge_by_conditions(symptoms=[s])[:1]
        symptom_knowledge.extend(sk)

    risk_level = next_cycle_risk.get('overall_risk', '低')
    risk_knowledge = match_knowledge_by_conditions(risk_level=risk_level)[:2]

    lifestyle_triggers = []
    lifestyle_analysis = get_lifestyle_analysis(df)
    for t in lifestyle_analysis.get('triggers', {}).get('high_risk_triggers', [])[:2]:
        factor = t.get('factor', '')
        if factor:
            lifestyle_triggers.append(factor)

    lifestyle_knowledge = match_knowledge_by_conditions(
        lifestyle_triggers=lifestyle_triggers
    )[:2]

    all_knowledge = next_phase_knowledge + symptom_knowledge + risk_knowledge + lifestyle_knowledge

    seen_ids = set()
    unique_knowledge = []
    for k in all_knowledge:
        if k['id'] not in seen_ids:
            seen_ids.add(k['id'])
            unique_knowledge.append(k)

    next_cycle_themes = set()
    for k in unique_knowledge:
        next_cycle_themes.add(k['theme'])

    return {
        'cycle_knowledge': unique_knowledge[:6],
        'next_cycle_themes': list(next_cycle_themes)[:5],
        'lifestyle_sources': lifestyle_triggers
    }
