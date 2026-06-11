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
        elif cycle_day <= ovulation_day - 2:
            current_phase = '卵泡期'
            mood_mod = 0.5
            energy_mod = 0.5
            appetite_mod = 0
            sleep_mod = -0.2
        elif cycle_day <= ovulation_day + 2:
            current_phase = '排卵期'
            mood_mod = 1.2
            energy_mod = 1.5
            appetite_mod = -0.3
            sleep_mod = -0.5
        elif cycle_day <= cycle_length - 7:
            current_phase = '黄体期'
            mood_mod = 0.3
            energy_mod = 0.2
            appetite_mod = 0.5
            sleep_mod = 0.1
        else:
            current_phase = '经前期'
            mood_mod = -1.8
            energy_mod = -1.0
            appetite_mod = 1.2
            sleep_mod = 0.8

        is_stress = date.date() in stress_dates
        if is_stress:
            mood_mod -= 1.5
            energy_mod -= 0.8
            sleep_mod -= 1.0

        mood_score = np.clip(base_mood + mood_mod + np.random.normal(0, 0.5), 0, 5)
        energy_score = np.clip(base_energy + energy_mod + np.random.normal(0, 0.4), 0, 4)
        appetite_score = np.clip(base_appetite + appetite_mod + np.random.normal(0, 0.4), 0, 4)
        sleep_hours = np.clip(base_sleep + sleep_mod + np.random.normal(0, 0.8), 3, 12)

        season = get_season(date)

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
            'cycle_length': cycle_length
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

    summary = {
        'total_records': len(df),
        'avg_mood': round(df['mood_score'].mean(), 2),
        'avg_energy': round(df['energy_level'].mean(), 2),
        'avg_sleep': round(df['sleep_hours'].mean(), 2),
        'avg_appetite': round(df['appetite'].mean(), 2),
        'patterns': patterns,
        'predictions': predictions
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
