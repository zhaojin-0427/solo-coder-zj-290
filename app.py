import dash
from dash import dcc, html, Input, Output, State, callback, ALL, MATCH, ctx
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import io
import base64

from data_manager import (
    init_data, save_record, get_data, detect_patterns,
    predict_next_cycle, generate_health_summary, filter_data,
    PHASE_OPTIONS, MOOD_OPTIONS, ENERGY_OPTIONS, APPETITE_OPTIONS,
    SYMPTOM_OPTIONS, INTERVENTION_OPTIONS,
    ALCOHOL_OPTIONS, MEDICATION_OPTIONS, SOCIAL_OPTIONS,
    BLEEDING_OPTIONS, PAIN_LEVEL_OPTIONS,
    get_season, get_symptom_frequency, get_symptom_by_phase,
    get_intervention_effectiveness, get_symptom_analysis, parse_list_field,
    get_lifestyle_analysis, get_lifestyle_correlation_matrix,
    get_lifestyle_phase_distribution, detect_lifestyle_triggers,
    detect_cycle_anomalies, get_anomaly_statistics, get_medical_reminders,
    predict_next_cycle_anomaly_risk, get_pain_bleeding_mood_data,
    BLEEDING_SCORE, PAIN_SCORE,
    KNOWLEDGE_THEMES, KNOWLEDGE_DATABASE,
    init_knowledge_user_data, save_knowledge_user_data,
    mark_knowledge_read, mark_knowledge_favorite, get_knowledge_statistics,
    match_knowledge_by_conditions, get_daily_suggestions,
    get_phase_care_suggestions, get_symptom_explanation,
    get_knowledge_by_theme, get_all_knowledge, get_cycle_knowledge_summary
)

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "个人月经周期与情绪波动关联分析台"

app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <style>
            .sidebar-col .form-label {
                white-space: nowrap;
            }
            .sidebar-col .rc-slider-mark-text {
                white-space: nowrap;
            }
            @media (max-width: 768px) {
                .sidebar-col {
                    min-height: auto !important;
                }
                .main-content-col h2 {
                    font-size: 1.5rem;
                }
                .calendar-table td {
                    padding: 4px !important;
                    font-size: 0.8rem;
                }
                .calendar-table th {
                    padding: 4px !important;
                    font-size: 0.8rem;
                }
                .card-body {
                    padding: 1rem !important;
                }
            }
            @media (max-width: 576px) {
                .main-content-col h2 {
                    font-size: 1.2rem;
                }
                .calendar-table td div {
                    font-size: 12px !important;
                }
            }
            .lifestyle-section {
                border-top: 2px dashed #dee2e6;
                padding-top: 1rem;
                margin-top: 0.5rem;
            }
            .trigger-risk-high {
                border-left: 4px solid #E74C3C;
                padding-left: 8px;
            }
            .trigger-risk-mid {
                border-left: 4px solid #F39C12;
                padding-left: 8px;
            }
            .trigger-positive {
                border-left: 4px solid #27AE60;
                padding-left: 8px;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

init_data()

PHASE_COLORS = {
    '月经期': '#FF6B6B',
    '卵泡期': '#4ECDC4',
    '排卵期': '#45B7D1',
    '黄体期': '#96CEB4',
    '经前期': '#FFEAA7',
    '未知': '#CCCCCC'
}

RISK_COLORS = {
    '低': '#27AE60',
    '中': '#F39C12',
    '高': '#E74C3C'
}


def create_mood_cycle_chart(df):
    fig = go.Figure()

    phase_colors = [PHASE_COLORS.get(p, '#CCCCCC') for p in df['phase']]

    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['mood_score'],
        mode='lines+markers',
        name='情绪评分',
        yaxis='y',
        line=dict(color='#E74C3C', width=2),
        marker=dict(size=6, color=phase_colors, line=dict(color='white', width=1)),
        hovertemplate='日期: %{x}<br>情绪: %{y}<br>阶段: %{text}',
        text=df['phase']
    ))

    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['cycle_day'],
        mode='lines',
        name='周期天数',
        yaxis='y2',
        line=dict(color='#3498DB', width=2, dash='dash'),
        opacity=0.7,
        hovertemplate='日期: %{x}<br>周期第 %{y} 天'
    ))

    for phase in PHASE_OPTIONS[:-1]:
        phase_data = df[df['phase'] == phase]
        if len(phase_data) > 0:
            fig.add_trace(go.Scatter(
                x=[None],
                y=[None],
                mode='markers',
                marker=dict(color=PHASE_COLORS[phase], size=10),
                name=phase,
                showlegend=True
            ))

    fig.update_layout(
        title=dict(text='情绪-周期双轴趋势图', font=dict(size=16)),
        xaxis=dict(title='日期', gridcolor='rgba(0,0,0,0.1)'),
        yaxis=dict(
            title='情绪评分 (0-5)',
            range=[0, 5.5],
            gridcolor='rgba(0,0,0,0.1)'
        ),
        yaxis2=dict(
            title='周期天数',
            range=[0, 35],
            overlaying='y',
            side='right',
            showgrid=False
        ),
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=-0.2, xanchor='center', x=0.5),
        height=400,
        margin=dict(l=60, r=60, t=60, b=100),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_energy_chart(df):
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['energy_level'],
        mode='lines+markers',
        name='体力等级',
        line=dict(color='#9B59B6', width=2),
        marker=dict(size=6, color='#9B59B6'),
        fill='tozeroy',
        fillcolor='rgba(155, 89, 182, 0.1)'
    ))

    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['sleep_hours'],
        mode='lines',
        name='睡眠时长',
        yaxis='y2',
        line=dict(color='#3498DB', width=2, dash='dot'),
        opacity=0.7
    ))

    fig.update_layout(
        title=dict(text='体力波动与睡眠时长', font=dict(size=16)),
        xaxis=dict(title='日期', gridcolor='rgba(0,0,0,0.1)'),
        yaxis=dict(
            title='体力等级 (0-4)',
            range=[0, 4.5],
            gridcolor='rgba(0,0,0,0.1)'
        ),
        yaxis2=dict(
            title='睡眠时长 (小时)',
            range=[0, 12],
            overlaying='y',
            side='right',
            showgrid=False
        ),
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=-0.2, xanchor='center', x=0.5),
        height=350,
        margin=dict(l=60, r=60, t=60, b=80),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_appetite_heatmap(df):
    df_copy = df.copy()
    dates = pd.to_datetime(df_copy['date'])
    df_copy = df_copy.assign(
        weekday=dates.dt.day_name(),
        week=dates.dt.isocalendar().week.astype(int)
    )

    pivot = df_copy.pivot_table(
        index='weekday',
        columns='week',
        values='appetite',
        aggfunc='mean'
    )

    weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    weekday_cn = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    pivot = pivot.reindex(weekday_order)

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[f'第{w}周' for w in pivot.columns],
        y=weekday_cn,
        colorscale='YlOrRd',
        hovertemplate='%{x} %{y}<br>食欲指数: %{z:.1f}',
        colorbar=dict(title='食欲指数')
    ))

    fig.update_layout(
        title=dict(text='食欲热力图（按周/星期）', font=dict(size=16)),
        height=350,
        margin=dict(l=60, r=60, t=60, b=40),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_correlation_heatmap(labels, matrix):
    if not labels or not matrix:
        fig = go.Figure()
        fig.update_layout(
            title=dict(text='生活方式-情绪相关性矩阵', font=dict(size=16)),
            height=400,
            plot_bgcolor='white',
            paper_bgcolor='white',
            annotations=[dict(text='暂无足够数据', x=0.5, y=0.5, showarrow=False, font=dict(size=16, color='gray'), xref='paper', yref='paper')]
        )
        return fig

    z = np.array(matrix, dtype=float)
    z = np.round(z, 2)

    fig = go.Figure(data=go.Heatmap(
        z=z,
        x=labels,
        y=labels,
        colorscale='RdBu_r',
        zmin=-1,
        zmax=1,
        text=z,
        texttemplate='%{text:.2f}',
        textfont=dict(size=10),
        hovertemplate='%{x} vs %{y}<br>相关系数: %{z:.2f}',
        colorbar=dict(title='相关系数')
    ))

    fig.update_layout(
        title=dict(text='生活方式-情绪相关性矩阵', font=dict(size=16)),
        height=400,
        xaxis=dict(tickangle=-30),
        margin=dict(l=120, r=30, t=60, b=80),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_exercise_sleep_mood_chart(df):
    if len(df) < 3:
        fig = go.Figure()
        fig.update_layout(
            title=dict(text='运动/睡眠/情绪联动趋势图', font=dict(size=16)),
            height=380,
            plot_bgcolor='white',
            paper_bgcolor='white',
            annotations=[dict(text='暂无足够数据', x=0.5, y=0.5, showarrow=False, font=dict(size=16, color='gray'), xref='paper', yref='paper')]
        )
        return fig

    df_sorted = df.sort_values('date').reset_index(drop=True)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df_sorted['date'],
        y=df_sorted['mood_score'],
        mode='lines',
        name='情绪评分',
        line=dict(color='#E74C3C', width=2.5),
        yaxis='y',
        hovertemplate='%{x|%Y-%m-%d}<br>情绪: %{y:.1f}'
    ))

    has_exercise = 'exercise_minutes' in df_sorted.columns and df_sorted['exercise_minutes'].sum() > 0
    if has_exercise:
        fig.add_trace(go.Bar(
            x=df_sorted['date'],
            y=df_sorted['exercise_minutes'],
            name='运动(分钟)',
            marker_color='rgba(46, 204, 113, 0.6)',
            yaxis='y2',
            hovertemplate='%{x|%Y-%m-%d}<br>运动: %{y:.0f}分钟',
            opacity=0.7
        ))

    fig.add_trace(go.Scatter(
        x=df_sorted['date'],
        y=df_sorted['sleep_hours'],
        mode='lines',
        name='睡眠(小时)',
        line=dict(color='#3498DB', width=2, dash='dash'),
        yaxis='y3',
        hovertemplate='%{x|%Y-%m-%d}<br>睡眠: %{y:.1f}h'
    ))

    fig.update_layout(
        title=dict(text='运动/睡眠/情绪联动趋势图', font=dict(size=16)),
        xaxis=dict(title='日期', gridcolor='rgba(0,0,0,0.08)', domain=[0.08, 1]),
        yaxis=dict(
            title='情绪评分',
            range=[0, 5.5],
            gridcolor='rgba(0,0,0,0.08)',
            color='#E74C3C'
        ),
        yaxis2=dict(
            title='运动(分钟)',
            overlaying='y',
            side='left',
            position=0,
            showgrid=False,
            color='#2ECC71'
        ),
        yaxis3=dict(
            title='睡眠(小时)',
            range=[0, 12],
            overlaying='y',
            side='right',
            showgrid=False,
            color='#3498DB'
        ),
        legend=dict(orientation='h', yanchor='bottom', y=-0.25, xanchor='center', x=0.5),
        height=380,
        margin=dict(l=10, r=60, t=60, b=100),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_high_risk_triggers_chart(triggers):
    high_risk = triggers.get('high_risk_triggers', [])
    if not high_risk:
        fig = go.Figure()
        fig.update_layout(
            title=dict(text='高风险触发因素排行', font=dict(size=16)),
            height=380,
            plot_bgcolor='white',
            paper_bgcolor='white',
            annotations=[dict(text='暂无显著触发因素', x=0.5, y=0.5, showarrow=False, font=dict(size=14, color='gray'), xref='paper', yref='paper')]
        )
        return fig

    top = high_risk[:8]
    labels = [f"{t['phase']}-{t['factor']}" for t in top]
    values = [abs(t['impact_value']) for t in top]
    severities = [t['severity'] for t in top]

    color_map = {'高': '#E74C3C', '中': '#F39C12', '正向': '#27AE60'}
    colors = [color_map.get(s, '#95A5A6') for s in severities]

    fig = go.Figure(data=[go.Bar(
        x=values,
        y=labels,
        orientation='h',
        marker_color=colors,
        text=[f"{v:.2f}" for v in values],
        textposition='auto',
        hovertemplate='%{y}<br>影响幅度: %{x:.2f}<extra></extra>'
    )])

    fig.update_layout(
        title=dict(text='高风险触发因素排行（影响幅度）', font=dict(size=16)),
        xaxis=dict(title='对情绪/体力的影响幅度', gridcolor='rgba(0,0,0,0.1)'),
        yaxis=dict(autorange='reversed'),
        height=380,
        margin=dict(l=180, r=30, t=60, b=40),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_phase_lifestyle_distribution_chart(phase_dist):
    if not phase_dist:
        fig = go.Figure()
        fig.update_layout(
            title=dict(text='周期阶段生活方式分布图', font=dict(size=16)),
            height=380,
            plot_bgcolor='white',
            paper_bgcolor='white',
            annotations=[dict(text='暂无数据', x=0.5, y=0.5, showarrow=False, font=dict(size=16, color='gray'), xref='paper', yref='paper')]
        )
        return fig

    phases = list(phase_dist.keys())
    avg_caffeine = [phase_dist[p]['avg_caffeine'] for p in phases]
    avg_exercise = [phase_dist[p]['avg_exercise'] for p in phases]
    avg_sleep = [phase_dist[p]['avg_sleep'] for p in phases]
    avg_screen = [phase_dist[p]['avg_screen'] for p in phases]

    phase_colors = [PHASE_COLORS.get(p, '#999') for p in phases]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=phases,
        y=avg_caffeine,
        name='咖啡因(杯)',
        marker_color='#8E44AD',
        text=[f"{v:.1f}" for v in avg_caffeine],
        textposition='auto',
        hovertemplate='%{x}<br>咖啡因: %{y:.1f}杯'
    ))

    fig.add_trace(go.Bar(
        x=phases,
        y=[e / 10 for e in avg_exercise],
        name='运动(÷10分钟)',
        marker_color='#27AE60',
        text=[f"{v:.0f}分" for v in avg_exercise],
        textposition='auto',
        hovertemplate='%{x}<br>运动: %{text}'
    ))

    fig.add_trace(go.Bar(
        x=phases,
        y=avg_sleep,
        name='睡眠(小时)',
        marker_color='#3498DB',
        text=[f"{v:.1f}h" for v in avg_sleep],
        textposition='auto',
        hovertemplate='%{x}<br>睡眠: %{y:.1f}h'
    ))

    fig.add_trace(go.Bar(
        x=phases,
        y=avg_screen,
        name='屏幕(小时)',
        marker_color='#E67E22',
        text=[f"{v:.1f}h" for v in avg_screen],
        textposition='auto',
        hovertemplate='%{x}<br>屏幕: %{y:.1f}h'
    ))

    fig.update_layout(
        title=dict(text='周期阶段生活方式分布（均值对比）', font=dict(size=16)),
        xaxis=dict(title='周期阶段', gridcolor='rgba(0,0,0,0.1)'),
        yaxis=dict(title='数值', gridcolor='rgba(0,0,0,0.1)'),
        barmode='group',
        legend=dict(orientation='h', yanchor='bottom', y=-0.25, xanchor='center', x=0.5),
        height=380,
        margin=dict(l=60, r=30, t=60, b=100),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_risk_calendar(predictions):
    risk_days = predictions['high_risk_days']

    today = datetime.now().date()
    start_date = today - timedelta(days=today.weekday())

    calendar_days = []
    for i in range(35):
        cal_date = start_date + timedelta(days=i)
        calendar_days.append(cal_date)

    weeks = []
    for i in range(0, len(calendar_days), 7):
        weeks.append(calendar_days[i:i+7])

    risk_dict = {}
    for day in risk_days:
        risk_dict[day['date']] = day

    table_rows = []
    for week in weeks:
        row_cells = []
        for day in week:
            date_str = day.strftime('%Y-%m-%d')
            risk_info = risk_dict.get(date_str)

            if risk_info:
                risk_color = RISK_COLORS.get(risk_info['risk_level'], '#CCCCCC')
                tooltip = f"{date_str}\n{risk_info['phase']}\n情绪预测: {risk_info['mood_prediction']}\n风险等级: {risk_info['risk_level']}"
                cell_style = {
                    'backgroundColor': risk_color,
                    'color': 'white',
                    'fontWeight': 'bold'
                }
            else:
                cell_style = {}
                tooltip = date_str

            is_today = day == today
            if is_today:
                cell_style['border'] = '3px solid #2C3E50'

            row_cells.append(html.Td(
                [
                    html.Div(day.day, style={'fontSize': '16px'}),
                    html.Div(
                        risk_info['phase'] if risk_info else '',
                        style={'fontSize': '10px', 'opacity': '0.8'}
                    ) if risk_info else None
                ],
                style=cell_style,
                title=tooltip,
                className='text-center p-2'
            ))
        table_rows.append(html.Tr(row_cells))

    calendar_table = dbc.Table(
        [
            html.Thead(html.Tr([
                html.Th('周一', className='text-center'),
                html.Th('周二', className='text-center'),
                html.Th('周三', className='text-center'),
                html.Th('周四', className='text-center'),
                html.Th('周五', className='text-center'),
                html.Th('周六', className='text-center'),
                html.Th('周日', className='text-center')
            ])),
            html.Tbody(table_rows)
        ],
        bordered=True,
        hover=True,
        responsive=True,
        className='calendar-table'
    )

    return calendar_table


def create_pain_bleeding_mood_chart(pbm_df):
    if len(pbm_df) < 3:
        fig = go.Figure()
        fig.update_layout(
            title=dict(text='疼痛-出血量-情绪联动图', font=dict(size=16)),
            height=380,
            plot_bgcolor='white',
            paper_bgcolor='white',
            annotations=[dict(text='暂无足够数据', x=0.5, y=0.5, showarrow=False, font=dict(size=16, color='gray'), xref='paper', yref='paper')]
        )
        return fig

    fig = go.Figure()

    phase_colors = [PHASE_COLORS.get(p, '#CCCCCC') for p in pbm_df['phase']]

    fig.add_trace(go.Scatter(
        x=pbm_df['date'],
        y=pbm_df['mood_score'],
        mode='lines+markers',
        name='情绪评分',
        yaxis='y',
        line=dict(color='#E74C3C', width=2),
        marker=dict(size=6, color=phase_colors, line=dict(color='white', width=1)),
        hovertemplate='%{x|%Y-%m-%d}<br>情绪: %{y:.1f}<br>阶段: %{text}',
        text=pbm_df['phase']
    ))

    fig.add_trace(go.Bar(
        x=pbm_df['date'],
        y=pbm_df['pain_score'],
        name='疼痛等级',
        marker_color='rgba(155, 89, 182, 0.5)',
        yaxis='y2',
        hovertemplate='%{x|%Y-%m-%d}<br>疼痛: %{text}',
        text=pbm_df['pain_label'],
        opacity=0.6
    ))

    fig.add_trace(go.Scatter(
        x=pbm_df['date'],
        y=pbm_df['bleeding_score'],
        mode='lines+markers',
        name='出血量',
        line=dict(color='#3498DB', width=2, dash='dot'),
        marker=dict(size=6, symbol='square'),
        yaxis='y3',
        hovertemplate='%{x|%Y-%m-%d}<br>出血量: %{text}',
        text=pbm_df['bleeding_label']
    ))

    clot_dates = pbm_df[pbm_df['has_clots'] == True]['date']
    if len(clot_dates) > 0:
        fig.add_trace(go.Scatter(
            x=clot_dates,
            y=[pbm_df['mood_score'].max() + 0.3] * len(clot_dates),
            mode='markers',
            name='出现血块',
            marker=dict(symbol='triangle-up', size=10, color='#E67E22'),
            hovertemplate='%{x|%Y-%m-%d}<br>出现血块',
            yaxis='y'
        ))

    fig.update_layout(
        title=dict(text='疼痛-出血量-情绪联动图', font=dict(size=16)),
        xaxis=dict(title='日期', gridcolor='rgba(0,0,0,0.08)', domain=[0.08, 1]),
        yaxis=dict(
            title='情绪评分',
            range=[0, 5.5],
            gridcolor='rgba(0,0,0,0.08)',
            color='#E74C3C'
        ),
        yaxis2=dict(
            title='疼痛等级',
            range=[0, 4.5],
            overlaying='y',
            side='left',
            position=0,
            showgrid=False,
            color='#9B59B6'
        ),
        yaxis3=dict(
            title='出血量',
            range=[0, 4.5],
            overlaying='y',
            side='right',
            showgrid=False,
            color='#3498DB'
        ),
        legend=dict(orientation='h', yanchor='bottom', y=-0.25, xanchor='center', x=0.5),
        height=380,
        margin=dict(l=10, r=60, t=60, b=100),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_anomaly_timeline(anomaly_result):
    events = anomaly_result.get('anomaly_events', [])
    if not events:
        return html.Div([
            html.I(className="fas fa-info-circle text-info me-2"),
            html.Small("暂无异常事件记录，继续保持规律记录", className="text-muted")
        ], className="p-4 text-center")

    recent_events = events[:15]

    timeline_items = []
    for event in recent_events:
        severity_color = {
            '高': 'danger',
            '中': 'warning',
            '低': 'info'
        }.get(event.get('severity', '中'), 'secondary')

        icon_map = {
            '周期过短': 'fa-calendar-minus',
            '周期过长': 'fa-calendar-plus',
            '经期持续时间异常延长': 'fa-clock',
            '经期过短': 'fa-hourglass-half',
            '出现血块': 'fa-droplet',
            '出血量异常': 'fa-tint',
            '疼痛等级异常': 'fa-bolt',
            '止痛药无效': 'fa-pills',
            '低情绪叠加高疼痛': 'fa-heart-broken',
            '频繁失眠叠加高压力': 'fa-moon'
        }

        icon = icon_map.get(event['type'], 'fa-exclamation-triangle')

        timeline_items.append(
            html.Div([
                html.Div([
                    html.I(className=f"fas {icon} text-white"),
                ], className=f"bg-{severity_color} rounded-circle d-flex align-items-center justify-content-center me-3",
                   style={'width': '36px', 'height': '36px', 'flexShrink': '0'}),
                html.Div([
                    html.Div([
                        html.Strong(event['type'], className=f"text-{severity_color}"),
                        html.Small(f" {event['date']}", className="text-muted ms-2")
                    ]),
                    html.Small(event['description'], className="text-muted d-block mt-1")
                ], className="flex-grow-1")
            ], className="d-flex align-items-start mb-3")
        )

    return html.Div(timeline_items, style={'maxHeight': '400px', 'overflowY': 'auto'})


def create_anomaly_stats_card(anomaly_stats):
    total = anomaly_stats.get('total_cycles', 0)
    abnormal = anomaly_stats.get('abnormal_cycle_count', 0)
    abnormal_ratio = anomaly_stats.get('abnormal_cycle_ratio', 0)
    high_risk = anomaly_stats.get('high_risk_count', 0)
    high_risk_ratio = anomaly_stats.get('high_risk_ratio', 0)
    normal = anomaly_stats.get('normal_cycle_count', 0)
    avg_cycle = anomaly_stats.get('avg_cycle_length', 0)
    avg_period = anomaly_stats.get('avg_period_length', 0)

    type_dist = anomaly_stats.get('type_distribution', {})
    type_items = []
    for t, c in sorted(type_dist.items(), key=lambda x: -x[1])[:5]:
        type_items.append(
            html.Div([
                html.Span(f"{t}: ", className="text-muted small"),
                html.Strong(f"{c}次", className="text-danger small")
            ], className="mb-1")
        )

    card = dbc.Card([
        dbc.CardHeader([
            html.H5([
                html.I(className="fas fa-chart-pie text-warning me-2"),
                "异常周期统计"
            ], className="mb-0")
        ]),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.Div(str(total), className="display-6 text-primary"),
                        html.Small("总周期数", className="text-muted d-block")
                    ], className="text-center p-2 bg-light rounded")
                ], xs=4),
                dbc.Col([
                    html.Div([
                        html.Div(f"{abnormal_ratio}%", className="display-6 text-warning"),
                        html.Small(f"异常占比({abnormal}个)", className="text-muted d-block")
                    ], className="text-center p-2 bg-light rounded")
                ], xs=4),
                dbc.Col([
                    html.Div([
                        html.Div(f"{high_risk_ratio}%", className="display-6 text-danger"),
                        html.Small(f"高风险({high_risk}个)", className="text-muted d-block")
                    ], className="text-center p-2 bg-light rounded")
                ], xs=4)
            ], className="mb-3"),
            html.Hr(),
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-calendar-alt text-info me-1"),
                        html.Small("平均周期长度: "),
                        html.Strong(f"{avg_cycle}天")
                    ], className="mb-2")
                ], xs=6),
                dbc.Col([
                    html.Div([
                        html.I(className="fas fa-hourglass-half text-info me-1"),
                        html.Small("平均经期长度: "),
                        html.Strong(f"{avg_period}天")
                    ], className="mb-2")
                ], xs=6)
            ]),
            html.Hr(),
            html.Div([
                html.Strong("异常类型分布:", className="small d-block mb-2"),
                html.Div(type_items if type_items else html.Small("暂无异常", className="text-muted"))
            ])
        ])
    ], className="h-100")

    return card


def create_medical_reminders_list(reminders):
    if not reminders:
        return html.Div([
            html.I(className="fas fa-info-circle text-info me-2"),
            html.Small("暂无就医提醒", className="text-muted")
        ], className="p-4 text-center")

    cards = []
    for r in reminders:
        color = r.get('color', 'primary')
        priority_map = {'紧急': 'bg-danger', '高': 'bg-warning', '中': 'bg-info', '常规': 'bg-success'}
        priority_bg = priority_map.get(r.get('priority', '常规'), 'bg-secondary')

        cards.append(
            dbc.Card([
                dbc.CardBody([
                    html.Div([
                        html.Div([
                            html.I(className=f"fas {r.get('icon', 'fa-stethoscope')} text-white"),
                        ], className=f"{priority_bg} rounded-circle d-flex align-items-center justify-content-center me-3 flex-shrink-0",
                           style={'width': '40px', 'height': '40px'}),
                        html.Div([
                            html.Div([
                                html.Strong(r['title']),
                                html.Span(f" [{r.get('priority', '常规')}]", className=f"text-{color} ms-1 small")
                            ]),
                            html.Small(r['description'], className="text-muted d-block mt-1"),
                            html.Div([
                                html.I(className="fas fa-arrow-right text-primary me-1 mt-2"),
                                html.Small(r.get('action', ''), className="text-primary fw-bold")
                            ], className="mt-1")
                        ], className="flex-grow-1")
                    ], className="d-flex align-items-start")
                ])
            ], className=f"mb-3 border-start border-4 border-{color}")
        )

    return html.Div(cards, style={'maxHeight': '400px', 'overflowY': 'auto'})


def create_anomaly_risk_prediction_card(risk_prediction):
    overall_risk = risk_prediction.get('overall_risk', '低')
    risk_score = risk_prediction.get('risk_score', 1.0)
    risk_factors = risk_prediction.get('risk_factors', [])
    observation_window = risk_prediction.get('observation_window', '')
    suggestions = risk_prediction.get('suggestions', [])

    risk_color = RISK_COLORS.get(overall_risk, '#CCCCCC')
    risk_text_color = 'danger' if overall_risk == '高' else ('warning' if overall_risk == '中' else 'success')

    factors_items = []
    if risk_factors:
        for f in risk_factors:
            factors_items.append(
                html.Div([
                    html.I(className="fas fa-exclamation-triangle text-warning me-1"),
                    html.Small(f, className="text-muted")
                ], className="mb-1")
            )

    suggestions_items = []
    for s in suggestions:
        suggestions_items.append(
            html.Div([
                html.I(className="fas fa-lightbulb text-info me-1"),
                html.Small(s, className="text-muted")
            ], className="mb-2")
        )

    card = dbc.Card([
        dbc.CardHeader([
            html.H5([
                html.I(className="fas fa-shield-alt me-2"),
                "下周期异常风险预测"
            ], className="mb-0")
        ]),
        dbc.CardBody([
            html.Div([
                html.Div([
                    html.Div(overall_risk + "风险",
                             className=f"display-6 text-center text-{risk_text_color} fw-bold",
                             style={'color': risk_color}),
                    html.Div([
                        html.Div([
                            html.Div(style={
                                'width': f'{min(risk_score / 3 * 100, 100)}%',
                                'height': '8px',
                                'backgroundColor': risk_color,
                                'borderRadius': '4px'
                            })
                        ], className="w-100 bg-light rounded", style={'height': '8px'})
                    ], className="mt-2 mb-2"),
                    html.Small(f"风险评分: {risk_score}/3.0", className="text-muted d-block text-center")
                ], className="mb-3 p-3 bg-light rounded")
            ]),
            html.Hr(),
            html.Div([
                html.Strong("风险触发因素:", className="small d-block mb-2"),
                html.Div(factors_items if factors_items else html.Small("未发现显著风险因素", className="text-success"))
            ], className="mb-3"),
            html.Hr(),
            html.Div([
                html.Strong("建议观察窗口:", className="small d-block mb-2"),
                html.Pre(observation_window, className="small text-muted bg-white p-2 rounded border-0",
                         style={'whiteSpace': 'pre-wrap', 'fontFamily': 'inherit'})
            ], className="mb-3"),
            html.Hr(),
            html.Div([
                html.Strong("健康建议:", className="small d-block mb-2"),
                html.Div(suggestions_items)
            ])
        ])
    ], className="h-100")

    return card


def create_prediction_card(predictions, risk_prediction=None, df=None):
    lifestyle_alerts = []
    reminders = predictions.get('lifestyle_risk_reminders', [])
    if reminders:
        lifestyle_alerts.append(html.Hr())
        lifestyle_alerts.append(html.Div([
            html.Strong("生活方式风险提醒", className="text-warning"),
            html.Div([
                html.Div([
                    html.I(className="fas fa-exclamation-triangle text-warning me-1"),
                    html.Small(r['warning'], className="text-muted d-block mt-1")
                ], className="mt-2 ms-1")
                for r in reminders
            ])
        ]))

    knowledge_section = []
    if df is not None and len(df) > 0:
        cycle_summary = get_cycle_knowledge_summary(df)
        next_themes = cycle_summary.get('next_cycle_themes', [])
        if next_themes:
            knowledge_section.append(html.Hr())
            knowledge_section.append(html.Div([
                html.I(className="bi bi-journal-text text-primary me-2"),
                html.Strong("下周期建议关注的科普主题:", className="text-primary"),
                html.Div([
                    dbc.Badge(t, color="primary", pill=True, className="me-1 mb-1")
                    for t in next_themes
                ], className="mt-2 ms-1")
            ]))

    card = dbc.Card([
        dbc.CardHeader([
            html.H5("周期预测", className="mb-0"),
            html.Small(f"平均周期: {predictions['avg_cycle_length']}天", className="text-muted")
        ]),
        dbc.CardBody([
            html.Div([
                html.Div([
                    html.Strong("下次经期:"),
                    html.Br(),
                    html.Span(
                        f"{predictions['next_period_start']} ~ {predictions['next_period_end']}",
                        className="text-danger"
                    )
                ], className="mb-3"),
                html.Div([
                    html.Strong("排卵期:"),
                    html.Br(),
                    html.Span(
                        predictions['next_ovulation'],
                        className="text-info"
                    )
                ], className="mb-3"),
                html.Div([
                    html.Strong("经前期开始:"),
                    html.Br(),
                    html.Span(
                        predictions['pms_start'],
                        className="text-warning"
                    )
                ]),
            ]),
            html.Hr(),
            html.Div([
                html.Strong("情绪波动窗口预测"),
                html.Br(),
                html.Small("未来30天高危情绪日标记在日历中")
            ]),
            html.Div(lifestyle_alerts),
            html.Div(knowledge_section)
        ])
    ], className="h-100")

    return card


def create_patterns_card(patterns, symptom_analysis=None, lifestyle_analysis=None, df=None):
    pms_drop = f"{patterns['pms_mood_drop']} 分" if patterns['pms_mood_drop'] is not None else "暂无数据"
    ovulation_boost = f"+{patterns['ovulation_energy_boost']} 级" if patterns['ovulation_energy_boost'] is not None else "暂无数据"
    stress_impact = f"-{patterns['stress_impact']} 分" if patterns['stress_impact'] is not None else "暂无对比数据"

    symptom_section = []
    if symptom_analysis:
        if symptom_analysis.get('most_common_symptom'):
            symptom_section.append(html.Hr())
            symptom_section.append(html.Div([
                html.I(className="fas fa-procedures text-danger me-2"),
                html.Strong("最常见症状:"),
                html.Span(symptom_analysis['most_common_symptom'], className="ms-2 text-danger")
            ], className="mb-2"))

        if symptom_analysis.get('high_freq_symptom_phases'):
            hfp = symptom_analysis['high_freq_symptom_phases']
            if hfp:
                top_hfp = hfp[0]
                symptom_section.append(html.Div([
                    html.I(className="fas fa-calendar-times text-warning me-2"),
                    html.Strong("高频症状阶段:"),
                    html.Span(
                        f"{top_hfp['phase']}（{top_hfp['symptom']}，{int(top_hfp['frequency']*100)}%）",
                        className="ms-2 text-warning"
                    )
                ], className="mb-2"))

        if symptom_analysis.get('most_effective_intervention'):
            mei = symptom_analysis['most_effective_intervention']
            if mei:
                improve_text = []
                if mei[1].get('mood_improve') and mei[1]['mood_improve'] > 0:
                    improve_text.append(f"情绪+{mei[1]['mood_improve']}")
                if mei[1].get('energy_improve') and mei[1]['energy_improve'] > 0:
                    improve_text.append(f"体力+{mei[1]['energy_improve']}")
                improve_str = "、".join(improve_text) if improve_text else "有效"
                symptom_section.append(html.Div([
                    html.I(className="fas fa-hand-holding-medical text-success me-2"),
                    html.Strong("最有效干预方式:"),
                    html.Span(f"{mei[0]}（{improve_str}）", className="ms-2 text-success")
                ], className="mb-2"))

        if symptom_analysis.get('next_cycle_symptom_windows'):
            windows = symptom_analysis['next_cycle_symptom_windows']
            if windows:
                symptom_section.append(html.Div([
                    html.I(className="fas fa-eye text-info me-2"),
                    html.Strong("下周期重点关注:"),
                    html.Div([
                        html.Div(w, className="ms-4 text-muted small") for w in windows
                    ])
                ]))

    lifestyle_section = []
    if lifestyle_analysis:
        triggers = lifestyle_analysis.get('triggers', {})
        all_insights = []
        for t in triggers.get('high_risk_triggers', [])[:3]:
            all_insights.append(('danger', t['insight']))
        for t in triggers.get('positive_patterns', [])[:2]:
            all_insights.append(('success', t['insight']))

        if all_insights:
            lifestyle_section.append(html.Hr())
            lifestyle_section.append(html.Div([
                html.I(className="fas fa-lightbulb text-info me-2"),
                html.Strong("个人生活方式规律识别:"),
                html.Div([
                    html.Div(
                        html.Small(insight, className="d-block mt-2"),
                        className=(
                            "trigger-risk-high" if cat == 'danger'
                            else "trigger-risk-mid" if cat == 'warning'
                            else "trigger-positive"
                        )
                    )
                    for cat, insight in all_insights
                ], className="mt-2 ms-1")
            ]))

    card = dbc.Card([
        dbc.CardHeader(html.H5("个人规律识别", className="mb-0")),
        dbc.CardBody([
            html.Div([
                html.Div([
                    html.I(className="fas fa-arrow-down text-danger me-2"),
                    html.Strong("情绪最低阶段:"),
                    html.Span(patterns['lowest_mood_phase'], className="ms-2 text-danger")
                ], className="mb-2"),
                html.Div([
                    html.I(className="fas fa-arrow-up text-success me-2"),
                    html.Strong("情绪最高阶段:"),
                    html.Span(patterns['highest_mood_phase'], className="ms-2 text-success")
                ], className="mb-2"),
                html.Div([
                    html.I(className="fas fa-bolt text-warning me-2"),
                    html.Strong("精力最旺盛阶段:"),
                    html.Span(patterns['highest_energy_phase'], className="ms-2 text-warning")
                ], className="mb-3"),
                html.Hr(),
                html.Div([
                    html.Strong("经前期情绪下降幅度:"),
                    html.Span(pms_drop, className="ms-2 text-warning")
                ], className="mb-2"),
                html.Div([
                    html.Strong("排卵期精力提升:"),
                    html.Span(ovulation_boost, className="ms-2 text-info")
                ], className="mb-2"),
                html.Div([
                    html.Strong("压力对情绪影响:"),
                    html.Span(stress_impact, className="ms-2 text-danger")
                ])
            ]),
            html.Div(symptom_section) if symptom_section else None,
            html.Div(lifestyle_section) if lifestyle_section else None,
            html.Div(_build_patterns_knowledge_section(df)) if df is not None and len(df) > 0 else None
        ])
    ], className="h-100")

    return card


def _build_patterns_knowledge_section(df):
    cycle_summary = get_cycle_knowledge_summary(df)
    cycle_knowledge = cycle_summary.get('cycle_knowledge', [])
    next_themes = cycle_summary.get('next_cycle_themes', [])

    children = [html.Hr()]

    if cycle_knowledge:
        children.append(html.Div([
            html.I(className="bi bi-star text-warning me-2"),
            html.Strong("本周期重点知识提醒:", className="text-warning"),
            html.Div([
                html.Div([
                    html.Span(f"📌 {k['title']}", className="d-block mb-1"),
                    html.Small(f"来源: {k.get('source', '权威医学指南')}", className="text-muted")
                ], className="ms-4 mb-2 border-start border-warning ps-2")
                for k in cycle_knowledge[:3]
            ])
        ]))

    if next_themes:
        children.append(html.Div([
            html.I(className="bi bi-bookmarks text-primary me-2"),
            html.Strong("个性化照护建议来源:", className="text-primary"),
            html.Div([
                html.Small("基于您的症状、生活方式和阶段数据匹配自内置知识库条目，参考《妇产科学》《中国女性经期健康指南》等权威资料。", className="text-muted d-block")
            ], className="mt-1 ms-4")
        ], className="mt-3"))

    return children


def create_symptom_frequency_chart(df):
    symptom_freq = get_symptom_frequency(df)
    if not symptom_freq:
        fig = go.Figure()
        fig.update_layout(
            title=dict(text='症状频率排行', font=dict(size=16)),
            height=350,
            plot_bgcolor='white',
            paper_bgcolor='white',
            annotations=[dict(text='暂无症状数据', x=0.5, y=0.5, showarrow=False, font=dict(size=16, color='gray'))]
        )
        return fig

    sorted_symptoms = sorted(symptom_freq.items(), key=lambda x: x[1], reverse=True)
    symptoms = [x[0] for x in sorted_symptoms]
    counts = [x[1] for x in sorted_symptoms]

    colors = ['#E74C3C', '#F39C12', '#9B59B6', '#3498DB', '#27AE60', '#1ABC9C']
    bar_colors = [colors[i % len(colors)] for i in range(len(symptoms))]

    fig = go.Figure(data=[go.Bar(
        x=symptoms,
        y=counts,
        marker_color=bar_colors,
        text=counts,
        textposition='auto',
        hovertemplate='%{x}<br>出现次数: %{y}'
    )])

    fig.update_layout(
        title=dict(text='症状频率排行', font=dict(size=16)),
        xaxis=dict(title='症状类型', gridcolor='rgba(0,0,0,0.1)'),
        yaxis=dict(title='出现次数', gridcolor='rgba(0,0,0,0.1)'),
        height=350,
        margin=dict(l=60, r=30, t=60, b=40),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_symptom_phase_stacked_chart(df):
    phase_symptom = get_symptom_by_phase(df)

    phases = [p for p in PHASE_OPTIONS if p != '未知']
    symptoms = SYMPTOM_OPTIONS

    has_data = False
    for p in phases:
        for s in symptoms:
            if phase_symptom.get(p, {}).get(s, 0) > 0:
                has_data = True
                break

    if not has_data:
        fig = go.Figure()
        fig.update_layout(
            title=dict(text='症状-周期阶段分布', font=dict(size=16)),
            height=350,
            plot_bgcolor='white',
            paper_bgcolor='white',
            annotations=[dict(text='暂无症状数据', x=0.5, y=0.5, showarrow=False, font=dict(size=16, color='gray'))]
        )
        return fig

    colors = ['#E74C3C', '#F39C12', '#9B59B6', '#3498DB', '#27AE60', '#1ABC9C']

    fig = go.Figure()
    for idx, symptom in enumerate(symptoms):
        counts = [phase_symptom.get(p, {}).get(symptom, 0) for p in phases]
        fig.add_trace(go.Bar(
            name=symptom,
            x=phases,
            y=counts,
            marker_color=colors[idx % len(colors)],
            hovertemplate=f'{symptom}<br>' + '阶段: %{x}<br>次数: %{y}'
        ))

    fig.update_layout(
        title=dict(text='症状-周期阶段堆叠图', font=dict(size=16)),
        xaxis=dict(title='周期阶段', gridcolor='rgba(0,0,0,0.1)'),
        yaxis=dict(title='症状出现次数', gridcolor='rgba(0,0,0,0.1)'),
        barmode='stack',
        height=350,
        legend=dict(orientation='h', yanchor='bottom', y=-0.25, xanchor='center', x=0.5),
        margin=dict(l=60, r=30, t=60, b=100),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_intervention_comparison_chart(df):
    effectiveness = get_intervention_effectiveness(df)
    if not effectiveness:
        fig = go.Figure()
        fig.update_layout(
            title=dict(text='干预前后情绪/体力改善对比', font=dict(size=16)),
            height=350,
            plot_bgcolor='white',
            paper_bgcolor='white',
            annotations=[dict(text='暂无干预数据', x=0.5, y=0.5, showarrow=False, font=dict(size=16, color='gray'))]
        )
        return fig

    interventions = list(effectiveness.keys())
    mood_improve = [
        effectiveness[i]['mood_improve'] if effectiveness[i].get('mood_improve') is not None else 0
        for i in interventions
    ]
    energy_improve = [
        effectiveness[i]['energy_improve'] if effectiveness[i].get('energy_improve') is not None else 0
        for i in interventions
    ]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name='情绪改善',
        x=interventions,
        y=mood_improve,
        marker_color='#E74C3C',
        hovertemplate='%{x}<br>情绪改善: %{y:.2f}',
        text=[f'{v:.2f}' if v != 0 else '' for v in mood_improve],
        textposition='auto'
    ))
    fig.add_trace(go.Bar(
        name='体力改善',
        x=interventions,
        y=energy_improve,
        marker_color='#9B59B6',
        hovertemplate='%{x}<br>体力改善: %{y:.2f}',
        text=[f'{v:.2f}' if v != 0 else '' for v in energy_improve],
        textposition='auto'
    ))

    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)

    fig.update_layout(
        title=dict(text='干预前后情绪/体力改善对比图', font=dict(size=16)),
        xaxis=dict(title='干预方式', gridcolor='rgba(0,0,0,0.1)'),
        yaxis=dict(title='改善幅度（正值表示有效）', gridcolor='rgba(0,0,0,0.1)'),
        barmode='group',
        height=350,
        legend=dict(orientation='h', yanchor='bottom', y=-0.2, xanchor='center', x=0.5),
        margin=dict(l=60, r=30, t=60, b=80),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig


def create_daily_suggestions_card(daily_suggestions):
    if not daily_suggestions or not daily_suggestions.get('suggestions'):
        return dbc.Card([
            dbc.CardHeader([
                html.I(className="bi bi-lightbulb me-2"),
                html.Strong("今日建议阅读"),
                html.Span(f" · {daily_suggestions.get('today_phase', '未知阶段')}", className="text-muted small")
            ]),
            dbc.CardBody([
                html.Div("暂无今日推荐，记录更多数据以获得个性化建议。", className="text-muted text-center py-3")
            ])
        ], className="mb-3 border-primary")

    phase = daily_suggestions.get('today_phase', '未知阶段')
    suggestions = daily_suggestions['suggestions'][:3]

    suggestion_items = []
    for idx, s in enumerate(suggestions):
        match_pct = int(s.get('match_percentage', 0))
        badge_color = "success" if match_pct >= 70 else ("warning" if match_pct >= 40 else "secondary")
        suggestion_items.append(
            html.Div([
                html.Div([
                    html.Strong(f"{idx + 1}. {s['title']}"),
                    dbc.Badge(f"{match_pct}%匹配", color=badge_color, className="ms-2", pill=True),
                    dbc.Badge(s['theme'], color="info", className="ms-1", pill=True)
                ], className="d-flex align-items-center mb-1"),
                html.Div(s.get('summary', ''), className="text-muted small mb-1"),
                html.Div([
                    dbc.Button("标记已读", id={'type': 'knowledge-read-btn', 'index': s['id']},
                               size="sm", color="outline-secondary", className="me-1"),
                    dbc.Button("收藏", id={'type': 'knowledge-fav-btn', 'index': s['id']},
                               size="sm", color="outline-warning")
                ], className="mt-2")
            ], className="border-bottom pb-2 mb-2")
        )

    if len(suggestion_items) > 0:
        suggestion_items[-1] = html.Div([
            html.Div([
                html.Strong(f"3. {suggestions[-1]['title']}"),
                dbc.Badge(f"{int(suggestions[-1].get('match_percentage', 0))}%匹配",
                          color="success" if int(suggestions[-1].get('match_percentage', 0)) >= 70
                          else ("warning" if int(suggestions[-1].get('match_percentage', 0)) >= 40 else "secondary"),
                          className="ms-2", pill=True),
                dbc.Badge(suggestions[-1]['theme'], color="info", className="ms-1", pill=True)
            ], className="d-flex align-items-center mb-1"),
            html.Div(suggestions[-1].get('summary', ''), className="text-muted small mb-1"),
            html.Div([
                dbc.Button("标记已读", id={'type': 'knowledge-read-btn', 'index': suggestions[-1]['id']},
                           size="sm", color="outline-secondary", className="me-1"),
                dbc.Button("收藏", id={'type': 'knowledge-fav-btn', 'index': suggestions[-1]['id']},
                           size="sm", color="outline-warning")
            ], className="mt-2")
        ], className="pb-1")

    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-lightbulb text-warning me-2"),
            html.Strong("今日建议阅读/照护提示"),
            html.Span(f" · {phase}", className="text-muted small")
        ], className="bg-warning bg-opacity-10"),
        dbc.CardBody(suggestion_items, className="py-3")
    ], className="mb-3 border-warning")


def create_knowledge_coverage_card(stats):
    coverage = stats.get('coverage_rate', 0.0)
    total = stats.get('total_knowledge', 0)
    read = stats.get('read_count', 0)
    favorite = stats.get('favorite_count', 0)

    progress_color = "success" if coverage >= 60 else ("warning" if coverage >= 30 else "danger")

    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-bar-chart-line me-2"),
            html.Strong("已读知识覆盖率")
        ]),
        dbc.CardBody([
            dbc.Progress(
                label=f"{coverage:.0f}%",
                value=coverage,
                color=progress_color,
                style={"height": "24px", "fontWeight": "bold"}
            ),
            html.Div([
                html.Small([
                    html.Span(f"📚 总计 {total} 条", className="me-3"),
                    html.Span(f"✅ 已读 {read} 条", className="me-3 text-success"),
                    html.Span(f"⭐ 收藏 {favorite} 条", className="text-warning")
                ])
            ], className="mt-2 text-center")
        ])
    ], className="mb-3")


def create_phase_care_card(phase):
    suggestions = get_phase_care_suggestions(phase)
    if not suggestions:
        return dbc.Card([
            dbc.CardHeader([
                html.I(className="bi bi-heart-pulse text-danger me-2"),
                html.Strong("阶段照护建议")
            ]),
            dbc.CardBody(html.Div("暂无阶段照护建议", className="text-muted text-center py-2"))
        ], className="mb-3")

    items = []
    for s in suggestions:
        items.append(
            html.Div([
                html.Div(html.Strong(f"🌿 {s['title']}"), className="mb-1"),
                html.Div(s.get('summary', ''), className="text-muted small"),
                html.Div([
                    html.Span("💡 照护要点: ", className="text-primary fw-bold small"),
                    html.Span(s.get('care_tip', ''), className="small")
                ], className="mt-1")
            ], className="border-start border-3 border-danger ps-3 mb-3 pb-2")
        )

    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-heart-pulse text-danger me-2"),
            html.Strong(f"阶段照护建议 · {phase}")
        ], className="bg-danger bg-opacity-10"),
        dbc.CardBody(items, className="py-3")
    ], className="mb-3 border-danger")


def create_symptom_explanation_panel(symptoms):
    if not symptoms:
        return dbc.Card([
            dbc.CardHeader([
                html.I(className="bi bi-file-medical me-2"),
                html.Strong("症状解释与观察要点")
            ]),
            dbc.CardBody(html.Div("记录症状后将显示相关解释与观察建议。", className="text-muted text-center py-2"))
        ], className="mb-3")

    all_explanations = []
    seen_ids = set()
    for sym in symptoms:
        exps = get_symptom_explanation(sym)
        for e in exps:
            if e['id'] not in seen_ids:
                seen_ids.add(e['id'])
                all_explanations.append(e)

    if not all_explanations:
        return dbc.Card([
            dbc.CardHeader([
                html.I(className="bi bi-file-medical me-2"),
                html.Strong("症状解释与观察要点")
            ]),
            dbc.CardBody(html.Div("暂无相关症状解释。", className="text-muted text-center py-2"))
        ], className="mb-3")

    items = []
    for e in all_explanations:
        items.append(
            dbc.AccordionItem([
                html.P(e.get('content', ''), className="mb-2"),
                html.Div([
                    html.Strong("🔍 观察要点: ", className="text-info"),
                    html.Span(e.get('observation', ''), className="small")
                ], className="mb-2"),
                html.Div([
                    html.Strong("⚠️ 就医指征: ", className="text-danger"),
                    html.Span(e.get('when_to_see_doctor', ''), className="small")
                ], className="mb-2"),
                html.Div([
                    html.Small("来源: ", className="text-muted"),
                    html.Small(e.get('source', ''), className="text-muted fst-italic")
                ])
            ], title=f"📋 {e['title']}")
        )

    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-file-medical text-info me-2"),
            html.Strong("症状解释与观察要点"),
            html.Span(f" · {len(symptoms)}个症状", className="text-muted small ms-2")
        ], className="bg-info bg-opacity-10"),
        dbc.CardBody([
            dbc.Accordion(items, start_collapsed=True, flush=True)
        ], className="py-2")
    ], className="mb-3 border-info")


def create_knowledge_recommendation_list(knowledge_list, user_data, theme_filter="全部", favorite_only=False):
    filtered = []
    for k in knowledge_list:
        if favorite_only and k['id'] not in user_data.get('favorites', []):
            continue
        if theme_filter != "全部" and k['theme'] != theme_filter:
            continue
        filtered.append(k)

    if not filtered:
        return html.Div([
            html.Div([
                html.Span(f"({len(filtered)})", className="text-muted small")
            ]),
            html.Div("没有符合筛选条件的知识条目。", className="text-muted text-center py-3")
        ])

    items = []
    for k in filtered:
        is_read = k['id'] in user_data.get('read', [])
        is_fav = k['id'] in user_data.get('favorites', [])
        read_icon = "✅ " if is_read else "⬜ "
        fav_icon = "⭐ " if is_fav else "☆ "
        items.append(
            html.Div([
                html.Div([
                    html.Span(fav_icon, className="text-warning"),
                    html.Span(read_icon, className="text-success"),
                    html.Strong(k['title']),
                    dbc.Badge(k['theme'], color="primary", className="ms-2", pill=True),
                    html.Span(f" · {k['duration']}", className="text-muted small")
                ], className="d-flex align-items-center mb-1"),
                html.Div(k.get('summary', ''), className="text-muted small mb-2"),
                dbc.Collapse([
                    html.Div(k.get('content', ''), className="mb-2"),
                    html.Div([
                        html.Small("观察要点: ", className="text-info fw-bold"),
                        html.Small(k.get('observation', ''))
                    ], className="mb-1"),
                    html.Div([
                        html.Small("就医指征: ", className="text-danger fw-bold"),
                        html.Small(k.get('when_to_see_doctor', ''))
                    ], className="mb-2"),
                    html.Div([
                        html.Small("来源: ", className="text-muted"),
                        html.Small(k.get('source', ''), className="text-muted fst-italic")
                    ])
                ], id={'type': 'knowledge-collapse', 'index': k['id']}, is_open=False),
                html.Div([
                    dbc.Button("展开/收起", id={'type': 'knowledge-toggle-btn', 'index': k['id']},
                               size="sm", color="outline-primary", className="me-1"),
                    dbc.Button("已读" if is_read else "标记已读",
                               id={'type': 'knowledge-read-btn', 'index': k['id']},
                               size="sm", color="success" if is_read else "outline-success", className="me-1"),
                    dbc.Button("已收藏" if is_fav else "收藏",
                               id={'type': 'knowledge-fav-btn', 'index': k['id']},
                               size="sm", color="warning" if is_fav else "outline-warning")
                ], className="mt-2")
            ], className="border-bottom pb-3 mb-3")
        )

    return html.Div([
        html.Div([
            html.Span(f"({len(filtered)})", className="text-muted small")
        ]),
        html.Div(items)
    ])


sidebar = dbc.Col([
    html.H4("每日记录", className="mb-4"),
    dbc.Card([
        dbc.CardBody([
            dbc.Form([
                html.Div([
                    dbc.Label("日期"),
                    dcc.DatePickerSingle(
                        id='record-date',
                        date=datetime.now().date(),
                        display_format='YYYY-MM-DD',
                        className='w-100'
                    )
                ], className="mb-3"),
                html.Div([
                    dbc.Label("经期阶段"),
                    dcc.Dropdown(
                        id='record-phase',
                        options=[{'label': p, 'value': p} for p in PHASE_OPTIONS],
                        value='未知',
                        clearable=False
                    )
                ], className="mb-3"),
                html.Div([
                    dbc.Label("情绪评分"),
                    dcc.Slider(
                        id='record-mood',
                        min=0,
                        max=5,
                        step=0.5,
                        value=3,
                        marks={i: str(i) for i in range(6)},
                        tooltip={'placement': 'bottom', 'always_visible': True}
                    ),
                    html.Div(id='mood-label-display', className="text-center text-muted small")
                ], className="mb-3"),
                html.Div([
                    dbc.Label("体力等级"),
                    dcc.Slider(
                        id='record-energy',
                        min=0,
                        max=4,
                        step=0.5,
                        value=2,
                        marks={i: str(i) for i in range(5)},
                        tooltip={'placement': 'bottom', 'always_visible': True}
                    ),
                    html.Div(id='energy-label-display', className="text-center text-muted small")
                ], className="mb-3"),
                html.Div([
                    dbc.Label("食欲变化"),
                    dcc.Slider(
                        id='record-appetite',
                        min=0,
                        max=4,
                        step=0.5,
                        value=2,
                        marks={i: str(i) for i in range(5)},
                        tooltip={'placement': 'bottom', 'always_visible': True}
                    ),
                    html.Div(id='appetite-label-display', className="text-center text-muted small")
                ], className="mb-3"),
                html.Div([
                    dbc.Label("睡眠时长 (小时)"),
                    dbc.Input(
                        id='record-sleep',
                        type='number',
                        value=7.5,
                        min=0,
                        max=24,
                        step=0.5
                    )
                ], className="mb-3"),
                html.Div([
                    dbc.Checklist(
                        options=[
                            {"label": "今日有压力事件", "value": True}
                        ],
                        value=[],
                        id='record-stress',
                        switch=True
                    )
                ], className="mb-3"),
                html.Div([
                    dbc.Label("症状标签（可多选）"),
                    dbc.Checklist(
                        options=[
                            {"label": s, "value": s} for s in SYMPTOM_OPTIONS
                        ],
                        value=[],
                        id='record-symptoms',
                        className="ms-2"
                    )
                ], className="mb-3"),
                html.Div([
                    dbc.Label("干预方式（可多选）"),
                    dbc.Checklist(
                        options=[
                            {"label": i, "value": i} for i in INTERVENTION_OPTIONS
                        ],
                        value=[],
                        id='record-interventions',
                        className="ms-2"
                    )
                ], className="mb-4"),

                html.Div([
                    html.H6([
                        html.I(className="fas fa-heartbeat text-danger me-2"),
                        "经期异常追踪"
                    ], className="text-danger mb-3"),

                    html.Div([
                        dbc.Label("出血量"),
                        dcc.Dropdown(
                            id='record-bleeding',
                            options=[{'label': b, 'value': b} for b in BLEEDING_OPTIONS],
                            value='无',
                            clearable=False
                        )
                    ], className="mb-3"),

                    html.Div([
                        dbc.Label("疼痛等级"),
                        dcc.Dropdown(
                            id='record-pain',
                            options=[{'label': p, 'value': p} for p in PAIN_LEVEL_OPTIONS],
                            value='无痛',
                            clearable=False
                        )
                    ], className="mb-3"),

                    html.Div([
                        dbc.Checklist(
                            options=[
                                {"label": "经期异常延长", "value": True},
                                {"label": "出现血块", "value": True},
                                {"label": "服用止痛药后仍无缓解", "value": True}
                            ],
                            value=[],
                            id='record-anomaly-flags',
                            className="ms-2"
                        )
                    ], className="mb-3"),

                ], className="lifestyle-section", style={'borderTop': '2px dashed #E74C3C', 'paddingTop': '1rem', 'marginTop': '0.5rem'}),

                html.Div([
                    html.H6([
                        html.I(className="fas fa-leaf text-success me-2"),
                        "生活方式记录"
                    ], className="text-success mb-3"),

                    html.Div([
                        dbc.Label("咖啡因摄入 (杯)"),
                        dbc.Input(
                            id='record-caffeine',
                            type='number',
                            value=0,
                            min=0,
                            max=10,
                            step=0.5
                        )
                    ], className="mb-3"),

                    html.Div([
                        dbc.Label("运动时长 (分钟)"),
                        dbc.Input(
                            id='record-exercise',
                            type='number',
                            value=0,
                            min=0,
                            max=300,
                            step=5
                        )
                    ], className="mb-3"),

                    html.Div([
                        dbc.Label("饮酒情况"),
                        dcc.Dropdown(
                            id='record-alcohol',
                            options=[{'label': a, 'value': a} for a in ALCOHOL_OPTIONS],
                            value='无',
                            clearable=False
                        )
                    ], className="mb-3"),

                    html.Div([
                        dbc.Label("用药情况"),
                        dcc.Dropdown(
                            id='record-medication',
                            options=[{'label': m, 'value': m} for m in MEDICATION_OPTIONS],
                            value='无',
                            clearable=False
                        )
                    ], className="mb-3"),

                    html.Div([
                        dbc.Label("屏幕使用时长 (小时)"),
                        dbc.Input(
                            id='record-screen',
                            type='number',
                            value=4,
                            min=0,
                            max=20,
                            step=0.5
                        )
                    ], className="mb-3"),

                    html.Div([
                        dbc.Label("社交活动强度"),
                        dcc.Dropdown(
                            id='record-social',
                            options=[{'label': s, 'value': s} for s in SOCIAL_OPTIONS],
                            value='轻度',
                            clearable=False
                        )
                    ], className="mb-3"),

                ], className="lifestyle-section"),

                dbc.Button(
                    "保存记录",
                    id='save-record-btn',
                    color='primary',
                    className='w-100 mt-3'
                )
            ])
        ])
    ]),
    html.Div(id='save-status', className="mt-3"),
    html.Div(id='sidebar-daily-suggestions', className="mt-3")
], xs=12, md=4, lg=3, className="bg-light p-4 sidebar-col", style={'maxHeight': '100vh', 'overflowY': 'auto'})


main_content = dbc.Col([
    html.H2("个人月经周期与情绪波动关联分析台", className="mb-4 text-center"),

    html.Div([
        dbc.Row([
            dbc.Col([
                dbc.Label("周期长度范围"),
                dcc.RangeSlider(
                    id='filter-cycle-length',
                    min=21,
                    max=35,
                    step=1,
                    value=[21, 35],
                    marks={i: str(i) for i in range(21, 36, 2)},
                    tooltip={'placement': 'bottom', 'always_visible': True}
                )
            ], xs=12, md=5),
            dbc.Col([
                dbc.Label("季节筛选"),
                dcc.Dropdown(
                    id='filter-season',
                    options=[
                        {'label': '全部', 'value': 'all'},
                        {'label': '春季', 'value': '春季'},
                        {'label': '夏季', 'value': '夏季'},
                        {'label': '秋季', 'value': '秋季'},
                        {'label': '冬季', 'value': '冬季'}
                    ],
                    value='all',
                    clearable=False
                )
            ], xs=6, md=3),
            dbc.Col([
                dbc.Label("压力事件"),
                dbc.Checklist(
                    options=[
                        {"label": "仅显示压力日", "value": True}
                    ],
                    value=[],
                    id='filter-stress',
                    switch=True,
                    className="mt-2"
                )
            ], xs=6, md=2),
            dbc.Col([
                dbc.Label(" "),
                dbc.DropdownMenu(
                    label="导出报告",
                    children=[
                        dbc.DropdownMenuItem("个人健康摘要", id="export-summary"),
                        dbc.DropdownMenuItem("周期详细报告", id="export-report"),
                    ],
                    color="success",
                    className="w-100",
                    toggle_style={"width": "100%"}
                ),
                dcc.Download(id="download-data")
            ], xs=12, md=2),
        ], className="mb-3 g-3"),

        html.Div([
            html.Div([
                html.I(className="fas fa-filter text-primary me-1"),
                html.Strong("高级筛选（生活方式与症状联动）", className="text-primary small")
            ], className="mb-2"),
            dbc.Row([
                dbc.Col([
                    dbc.Label("周期阶段", className="small mb-1"),
                    dcc.Dropdown(
                        id='filter-phases',
                        options=[{'label': p, 'value': p} for p in PHASE_OPTIONS if p != '未知'],
                        value=[],
                        multi=True,
                        clearable=True,
                        placeholder="选择阶段..."
                    )
                ], xs=12, sm=6, md=3),
                dbc.Col([
                    dbc.Label("症状标签", className="small mb-1"),
                    dcc.Dropdown(
                        id='filter-symptoms',
                        options=[{'label': s, 'value': s} for s in SYMPTOM_OPTIONS],
                        value=[],
                        multi=True,
                        clearable=True,
                        placeholder="含任一症状..."
                    )
                ], xs=12, sm=6, md=3),
                dbc.Col([
                    dbc.Label("咖啡因 (杯)", className="small mb-1"),
                    dcc.RangeSlider(
                        id='filter-caffeine',
                        min=0,
                        max=8,
                        step=0.5,
                        value=[0, 8],
                        marks={i: str(i) for i in range(0, 9, 2)},
                        tooltip={'placement': 'bottom', 'always_visible': False}
                    )
                ], xs=12, sm=6, md=3),
                dbc.Col([
                    dbc.Label("运动时长 (分钟)", className="small mb-1"),
                    dcc.RangeSlider(
                        id='filter-exercise',
                        min=0,
                        max=180,
                        step=10,
                        value=[0, 180],
                        marks={i: str(i) for i in range(0, 181, 30)},
                        tooltip={'placement': 'bottom', 'always_visible': False}
                    )
                ], xs=12, sm=6, md=3),
            ], className="g-2 mb-2"),
            dbc.Row([
                dbc.Col([
                    dbc.Label("饮酒情况", className="small mb-1"),
                    dcc.Dropdown(
                        id='filter-alcohol',
                        options=[{'label': a, 'value': a} for a in ALCOHOL_OPTIONS],
                        value=[],
                        multi=True,
                        clearable=True,
                        placeholder="任选..."
                    )
                ], xs=12, sm=6, md=3),
                dbc.Col([
                    dbc.Label("用药情况", className="small mb-1"),
                    dcc.Dropdown(
                        id='filter-medication',
                        options=[{'label': m, 'value': m} for m in MEDICATION_OPTIONS],
                        value=[],
                        multi=True,
                        clearable=True,
                        placeholder="任选..."
                    )
                ], xs=12, sm=6, md=3),
                dbc.Col([
                    dbc.Label("屏幕时长 (小时)", className="small mb-1"),
                    dcc.RangeSlider(
                        id='filter-screen',
                        min=0,
                        max=16,
                        step=0.5,
                        value=[0, 16],
                        marks={i: str(i) for i in range(0, 17, 4)},
                        tooltip={'placement': 'bottom', 'always_visible': False}
                    )
                ], xs=12, sm=6, md=3),
                dbc.Col([
                    dbc.Label("社交强度", className="small mb-1"),
                    dcc.Dropdown(
                        id='filter-social',
                        options=[{'label': s, 'value': s} for s in SOCIAL_OPTIONS],
                        value=[],
                        multi=True,
                        clearable=True,
                        placeholder="任选..."
                    )
                ], xs=12, sm=6, md=3),
            ], className="g-2 mb-2"),
            dbc.Row([
                dbc.Col([
                    dbc.Label("出血量", className="small mb-1"),
                    dcc.Dropdown(
                        id='filter-bleeding',
                        options=[{'label': b, 'value': b} for b in BLEEDING_OPTIONS if b != '无'],
                        value=[],
                        multi=True,
                        clearable=True,
                        placeholder="任选..."
                    )
                ], xs=12, sm=6, md=3),
                dbc.Col([
                    dbc.Label("疼痛等级", className="small mb-1"),
                    dcc.Dropdown(
                        id='filter-pain',
                        options=[{'label': p, 'value': p} for p in PAIN_LEVEL_OPTIONS if p != '无痛'],
                        value=[],
                        multi=True,
                        clearable=True,
                        placeholder="任选..."
                    )
                ], xs=12, sm=6, md=3),
                dbc.Col([
                    dbc.Label("异常标记", className="small mb-1 mt-2"),
                    dbc.Checklist(
                        options=[
                            {"label": "仅含血块", "value": 'clots'},
                            {"label": "仅止痛药无效", "value": 'painkiller_fail'}
                        ],
                        value=[],
                        id='filter-anomaly-flags',
                        switch=True,
                        className="ms-2"
                    )
                ], xs=12, sm=6, md=3),
                dbc.Col([
                    dbc.Label(" "),
                    html.Div([
                        html.I(className="fas fa-info-circle text-info me-1"),
                        html.Small("周期异常追踪模块已启用", className="text-info")
                    ], className="mt-2")
                ], xs=12, sm=6, md=3),
            ], className="g-2"),
        ], className="bg-light p-3 rounded mb-4", style={'border': '1px solid #e9ecef'})
    ]),

    dbc.Row([
        dbc.Col([
            dcc.Graph(id='mood-cycle-chart')
        ], width=12)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            dcc.Graph(id='energy-chart')
        ], xs=12, lg=7),
        dbc.Col([
            dcc.Graph(id='appetite-heatmap')
        ], xs=12, lg=5)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.H5("高危情绪预警日历", className="mb-3"),
            html.Div(id='risk-calendar')
        ], xs=12, lg=8),
        dbc.Col([
            html.Div(id='prediction-card')
        ], xs=12, lg=4)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.Div(id='anomaly-risk-prediction-card')
        ], xs=12, lg=6),
        dbc.Col([
            html.Div(id='anomaly-stats-card')
        ], xs=12, lg=6)
    ], className="mb-4"),

    html.Hr(className="my-4"),
    dbc.Row([
        dbc.Col([
            html.H5([
                html.I(className="fas fa-exclamation-triangle text-danger me-2"),
                "周期异常与就医建议追踪"
            ], className="mb-3 text-center")
        ], width=12)
    ]),

    dbc.Row([
        dbc.Col([
            html.H6([
                html.I(className="fas fa-stream text-primary me-1"),
                "周期异常事件时间线"
            ], className="mb-3"),
            html.Div(id='anomaly-timeline', className="bg-light p-3 rounded",
                     style={'maxHeight': '420px', 'overflowY': 'auto'})
        ], xs=12, lg=6),
        dbc.Col([
            html.H6([
                html.I(className="fas fa-chart-line text-info me-1"),
                "疼痛-出血量-情绪联动图"
            ], className="mb-3"),
            dcc.Graph(id='pain-bleeding-mood-chart')
        ], xs=12, lg=6)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.H6([
                html.I(className="fas fa-user-md text-danger me-1"),
                "就医关注提醒列表"
            ], className="mb-3"),
            html.Div(id='medical-reminders-list', className="bg-light p-3 rounded",
                     style={'maxHeight': '420px', 'overflowY': 'auto'})
        ], width=12)
    ], className="mb-4"),

    html.Hr(className="my-4"),
    dbc.Row([
        dbc.Col([
            html.H5([
                html.I(className="fas fa-heart-pulse text-danger me-2"),
                "生活方式触发因素分析"
            ], className="mb-3 text-center")
        ], width=12)
    ]),

    dbc.Row([
        dbc.Col([
            dcc.Graph(id='correlation-heatmap')
        ], xs=12, lg=6),
        dbc.Col([
            dcc.Graph(id='high-risk-triggers-chart')
        ], xs=12, lg=6)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            dcc.Graph(id='exercise-sleep-mood-chart')
        ], xs=12, lg=7),
        dbc.Col([
            dcc.Graph(id='phase-lifestyle-chart')
        ], xs=12, lg=5)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.H5("症状与干预关联分析", className="mb-3"),
            html.Hr(),
        ], width=12)
    ]),

    dbc.Row([
        dbc.Col([
            dcc.Graph(id='symptom-frequency-chart')
        ], xs=12, lg=5),
        dbc.Col([
            dcc.Graph(id='symptom-phase-chart')
        ], xs=12, lg=7)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            dcc.Graph(id='intervention-comparison-chart')
        ], width=12)
    ], className="mb-4"),

    html.Hr(className="my-4"),
    html.Div([
        html.H3("📚 周期知识库与个性化科普助手", className="text-center mb-4 text-primary"),
        html.P("根据您的周期阶段、症状和生活方式，为您推荐个性化的健康科普内容与照护建议。",
               className="text-center text-muted mb-4")
    ]),

    dbc.Row([
        dbc.Col([
            html.Div(id='daily-suggestions-card')
        ], xs=12, lg=7),
        dbc.Col([
            html.Div(id='knowledge-coverage-card')
        ], xs=12, lg=5)
    ], className="mb-4 g-3"),

    dbc.Row([
        dbc.Col([
            html.Div(id='phase-care-card')
        ], xs=12, lg=6),
        dbc.Col([
            html.Div(id='symptom-explanation-panel')
        ], xs=12, lg=6)
    ], className="mb-4 g-3"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.I(className="bi bi-book text-primary me-2"),
                    html.Strong("知识推荐列表")
                ]),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            dcc.Dropdown(
                                id='knowledge-theme-filter',
                                options=[{"label": "全部主题", "value": "全部"}] +
                                        [{"label": t, "value": t} for t in KNOWLEDGE_THEMES],
                                value="全部",
                                clearable=False
                            )
                        ], width=8),
                        dbc.Col([
                            dbc.Switch(
                                id='knowledge-favorite-switch',
                                label="仅显示收藏",
                                value=False,
                                className="mt-2"
                            )
                        ], width=4)
                    ], className="mb-3"),
                    html.Div(id='knowledge-recommendation-list-content')
                ], className="py-3")
            ], className="mb-3 border-primary")
        ], width=12)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.Div(id='patterns-card')
        ], width=12)
    ])
], xs=12, md=8, lg=9, className="p-4 main-content-col")


app.layout = dbc.Container([
    dbc.Row([
        sidebar,
        main_content
    ], className="g-0"),
    dcc.Store(id='knowledge-data-store', data={'version': 0}),
    dcc.Store(id='knowledge-collapse-store', data={})
], fluid=True)


@callback(
    Output('mood-label-display', 'children'),
    Input('record-mood', 'value')
)
def update_mood_label(value):
    idx = min(int(round(value)), 5)
    return MOOD_OPTIONS[idx]


@callback(
    Output('energy-label-display', 'children'),
    Input('record-energy', 'value')
)
def update_energy_label(value):
    idx = min(int(round(value)), 4)
    return ENERGY_OPTIONS[idx]


@callback(
    Output('appetite-label-display', 'children'),
    Input('record-appetite', 'value')
)
def update_appetite_label(value):
    idx = min(int(round(value)), 4)
    return APPETITE_OPTIONS[idx]


@callback(
    Output('save-status', 'children'),
    Output('mood-cycle-chart', 'figure'),
    Output('energy-chart', 'figure'),
    Output('appetite-heatmap', 'figure'),
    Output('risk-calendar', 'children'),
    Output('prediction-card', 'children'),
    Output('patterns-card', 'children'),
    Output('symptom-frequency-chart', 'figure'),
    Output('symptom-phase-chart', 'figure'),
    Output('intervention-comparison-chart', 'figure'),
    Output('correlation-heatmap', 'figure'),
    Output('exercise-sleep-mood-chart', 'figure'),
    Output('high-risk-triggers-chart', 'figure'),
    Output('phase-lifestyle-chart', 'figure'),
    Output('pain-bleeding-mood-chart', 'figure'),
    Output('anomaly-timeline', 'children'),
    Output('anomaly-stats-card', 'children'),
    Output('medical-reminders-list', 'children'),
    Output('anomaly-risk-prediction-card', 'children'),
    Output('sidebar-daily-suggestions', 'children'),
    Output('daily-suggestions-card', 'children'),
    Output('knowledge-coverage-card', 'children'),
    Output('phase-care-card', 'children'),
    Output('symptom-explanation-panel', 'children'),
    Output('knowledge-recommendation-list-content', 'children'),
    Input('save-record-btn', 'n_clicks'),
    Input('filter-cycle-length', 'value'),
    Input('filter-season', 'value'),
    Input('filter-stress', 'value'),
    Input('filter-phases', 'value'),
    Input('filter-symptoms', 'value'),
    Input('filter-caffeine', 'value'),
    Input('filter-exercise', 'value'),
    Input('filter-alcohol', 'value'),
    Input('filter-medication', 'value'),
    Input('filter-screen', 'value'),
    Input('filter-social', 'value'),
    Input('filter-bleeding', 'value'),
    Input('filter-pain', 'value'),
    Input('filter-anomaly-flags', 'value'),
    Input('knowledge-theme-filter', 'value'),
    Input('knowledge-favorite-switch', 'value'),
    Input('knowledge-data-store', 'data'),
    State('record-date', 'date'),
    State('record-phase', 'value'),
    State('record-mood', 'value'),
    State('record-energy', 'value'),
    State('record-appetite', 'value'),
    State('record-sleep', 'value'),
    State('record-stress', 'value'),
    State('record-symptoms', 'value'),
    State('record-interventions', 'value'),
    State('record-caffeine', 'value'),
    State('record-exercise', 'value'),
    State('record-alcohol', 'value'),
    State('record-medication', 'value'),
    State('record-screen', 'value'),
    State('record-social', 'value'),
    State('record-bleeding', 'value'),
    State('record-pain', 'value'),
    State('record-anomaly-flags', 'value'),
    prevent_initial_call=False
)
def update_dashboard(n_clicks, cycle_range, season, stress_filter,
                     filter_phases, filter_symptoms,
                     filter_caffeine, filter_exercise,
                     filter_alcohol, filter_medication,
                     filter_screen, filter_social,
                     filter_bleeding, filter_pain, filter_anomaly_flags,
                     knowledge_theme, knowledge_fav_only, knowledge_store,
                     rec_date, rec_phase, rec_mood, rec_energy, rec_appetite, rec_sleep, rec_stress,
                     rec_symptoms, rec_interventions,
                     rec_caffeine, rec_exercise, rec_alcohol, rec_medication, rec_screen, rec_social,
                     rec_bleeding, rec_pain, rec_anomaly_flags):
    ctx = dash.callback_context
    triggered = ctx.triggered[0]['prop_id'].split('.')[0] if ctx.triggered else None

    status = None

    if triggered == 'save-record-btn' and n_clicks:
        mood_idx = min(int(round(rec_mood)), 5)
        energy_idx = min(int(round(rec_energy)), 4)
        appetite_idx = min(int(round(rec_appetite)), 4)

        date_obj = datetime.strptime(rec_date, '%Y-%m-%d')
        season_val = get_season(date_obj)

        anomaly_flags = rec_anomaly_flags if rec_anomaly_flags else []

        record = {
            'date': rec_date,
            'phase': rec_phase,
            'mood_score': rec_mood,
            'mood_label': MOOD_OPTIONS[mood_idx],
            'energy_level': rec_energy,
            'energy_label': ENERGY_OPTIONS[energy_idx],
            'appetite': rec_appetite,
            'appetite_label': APPETITE_OPTIONS[appetite_idx],
            'sleep_hours': rec_sleep,
            'stress_event': len(rec_stress) > 0,
            'season': season_val,
            'symptoms': ','.join(rec_symptoms) if rec_symptoms else '',
            'interventions': ','.join(rec_interventions) if rec_interventions else '',
            'caffeine_cups': float(rec_caffeine) if rec_caffeine is not None else 0,
            'exercise_minutes': int(rec_exercise) if rec_exercise is not None else 0,
            'alcohol': rec_alcohol if rec_alcohol else '无',
            'medication': rec_medication if rec_medication else '无',
            'screen_hours': float(rec_screen) if rec_screen is not None else 0,
            'social_intensity': rec_social if rec_social else '轻度',
            'bleeding_level': rec_bleeding if rec_bleeding else '无',
            'pain_level': rec_pain if rec_pain else '无痛',
            'period_prolonged': True in anomaly_flags if anomaly_flags else False,
            'has_clots': 'clots' in anomaly_flags if anomaly_flags else False,
            'painkiller_ineffective': 'painkiller_fail' in anomaly_flags if anomaly_flags else False
        }

        save_record(record)
        status = dbc.Alert("记录保存成功！异常追踪数据已同步更新。", color="success", dismissable=True, duration=3000)

    df = get_data()

    seasons = None
    if season and season != 'all':
        seasons = [season]

    stress_only = len(stress_filter) > 0 if stress_filter else False

    caffeine_range = None
    if filter_caffeine and filter_caffeine != [0, 8]:
        caffeine_range = filter_caffeine

    exercise_range = None
    if filter_exercise and filter_exercise != [0, 180]:
        exercise_range = filter_exercise

    alcohol_opts = None
    if filter_alcohol and len(filter_alcohol) > 0:
        alcohol_opts = filter_alcohol

    medication_opts = None
    if filter_medication and len(filter_medication) > 0:
        medication_opts = filter_medication

    screen_range = None
    if filter_screen and filter_screen != [0, 16]:
        screen_range = filter_screen

    social_opts = None
    if filter_social and len(filter_social) > 0:
        social_opts = filter_social

    phases_filter = None
    if filter_phases and len(filter_phases) > 0:
        phases_filter = filter_phases

    symptoms_filter = None
    if filter_symptoms and len(filter_symptoms) > 0:
        symptoms_filter = filter_symptoms

    bleeding_opts = None
    if filter_bleeding and len(filter_bleeding) > 0:
        bleeding_opts = filter_bleeding

    pain_opts = None
    if filter_pain and len(filter_pain) > 0:
        pain_opts = filter_pain

    has_clots_only = filter_anomaly_flags and 'clots' in filter_anomaly_flags
    painkiller_fail_only = filter_anomaly_flags and 'painkiller_fail' in filter_anomaly_flags

    filtered_df = filter_data(
        df,
        cycle_length_range=cycle_range if cycle_range != [21, 35] else None,
        seasons=seasons,
        stress_only=stress_only,
        phases=phases_filter,
        symptoms=symptoms_filter,
        caffeine_range=caffeine_range,
        exercise_range=exercise_range,
        alcohol_options=alcohol_opts,
        medication_options=medication_opts,
        screen_range=screen_range,
        social_options=social_opts,
        bleeding_levels=bleeding_opts,
        pain_levels=pain_opts,
        has_clots_only=has_clots_only,
        painkiller_ineffective_only=painkiller_fail_only
    )

    if len(filtered_df) < 2:
        filtered_df = df

    mood_fig = create_mood_cycle_chart(filtered_df)
    energy_fig = create_energy_chart(filtered_df)
    appetite_fig = create_appetite_heatmap(filtered_df)

    symptom_freq_fig = create_symptom_frequency_chart(filtered_df)
    symptom_phase_fig = create_symptom_phase_stacked_chart(filtered_df)
    intervention_fig = create_intervention_comparison_chart(filtered_df)

    lifestyle_analysis = get_lifestyle_analysis(filtered_df)
    corr_labels = lifestyle_analysis.get('correlation_labels', [])
    corr_matrix = lifestyle_analysis.get('correlation_matrix', [])
    corr_fig = create_correlation_heatmap(corr_labels, corr_matrix)
    esm_fig = create_exercise_sleep_mood_chart(filtered_df)
    hrt_fig = create_high_risk_triggers_chart(lifestyle_analysis.get('triggers', {}))
    pl_fig = create_phase_lifestyle_distribution_chart(lifestyle_analysis.get('phase_distribution', {}))

    predictions = predict_next_cycle(df)
    patterns = detect_patterns(filtered_df)
    symptom_analysis = get_symptom_analysis(filtered_df)

    anomaly_result = detect_cycle_anomalies(df)
    anomaly_stats = get_anomaly_statistics(anomaly_result)
    medical_reminders = get_medical_reminders(anomaly_result, df)
    next_cycle_risk = predict_next_cycle_anomaly_risk(anomaly_result, df)

    pbm_df = get_pain_bleeding_mood_data(filtered_df)
    pbm_fig = create_pain_bleeding_mood_chart(pbm_df)
    anomaly_timeline = create_anomaly_timeline(anomaly_result)
    anomaly_stats_card = create_anomaly_stats_card(anomaly_stats)
    medical_list = create_medical_reminders_list(medical_reminders)
    risk_pred_card = create_anomaly_risk_prediction_card(next_cycle_risk)

    calendar = create_risk_calendar(predictions)
    pred_card = create_prediction_card(predictions, next_cycle_risk, df)
    pattern_card = create_patterns_card(patterns, symptom_analysis, lifestyle_analysis, df)

    daily_sug = get_daily_suggestions(df)
    sidebar_daily_sug = create_daily_suggestions_card(daily_sug)
    daily_sug_card = create_daily_suggestions_card(daily_sug)
    knowledge_stats = get_knowledge_statistics()
    knowledge_coverage_card = create_knowledge_coverage_card(knowledge_stats)

    today_phase = daily_sug.get('today_phase', '未知')
    phase_care_card = create_phase_care_card(today_phase)

    recent_symptoms = daily_sug.get('today_symptoms', [])
    if rec_symptoms and isinstance(rec_symptoms, list) and len(rec_symptoms) > 0:
        recent_symptoms = list(set(recent_symptoms + rec_symptoms))
    symptom_panel = create_symptom_explanation_panel(recent_symptoms)

    user_knowledge_data = init_knowledge_user_data()
    matched_knowledge = daily_sug.get('suggestions', [])
    if len(matched_knowledge) < 5:
        all_k = match_knowledge_by_conditions(
            phase=today_phase if today_phase != '未知' else None,
            symptoms=recent_symptoms if recent_symptoms else None
        )
        existing_ids = {k['id'] for k in matched_knowledge}
        for k in all_k:
            if k['id'] not in existing_ids:
                matched_knowledge.append(k)
    theme_filter_val = knowledge_theme if knowledge_theme else "全部"
    fav_only_val = bool(knowledge_fav_only) if knowledge_fav_only is not None else False
    knowledge_list = create_knowledge_recommendation_list(
        matched_knowledge, user_knowledge_data,
        theme_filter=theme_filter_val, favorite_only=fav_only_val
    )

    return status, mood_fig, energy_fig, appetite_fig, calendar, pred_card, pattern_card, \
        symptom_freq_fig, symptom_phase_fig, intervention_fig, \
        corr_fig, esm_fig, hrt_fig, pl_fig, \
        pbm_fig, anomaly_timeline, anomaly_stats_card, medical_list, risk_pred_card, \
        sidebar_daily_sug, daily_sug_card, knowledge_coverage_card, phase_care_card, symptom_panel, knowledge_list


@callback(
    Output('download-data', 'data'),
    Input('export-summary', 'n_clicks'),
    Input('export-report', 'n_clicks'),
    prevent_initial_call=True
)
def export_data(export_summary, export_report):
    ctx = dash.callback_context
    triggered = ctx.triggered[0]['prop_id'].split('.')[0] if ctx.triggered else None

    df = get_data()
    summary = generate_health_summary(df)

    if triggered == 'export-summary':
        content = generate_summary_text(summary, df)
        return dict(content=content, filename='个人健康摘要.txt', type='text/plain')

    elif triggered == 'export-report':
        content = generate_report_text(df, summary)
        return dict(content=content, filename='周期详细报告.txt', type='text/plain')

    return None


def generate_summary_text(summary, df=None):
    symptom_analysis = summary.get('symptom_analysis', {})
    lifestyle_analysis = summary.get('lifestyle_analysis', {})

    symptoms_text = ""
    if symptom_analysis.get('symptom_frequency'):
        freq = symptom_analysis['symptom_frequency']
        sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        symptoms_text = "\n".join([f"  {k}: {v} 次" for k, v in sorted_freq])

    hfp_text = ""
    if symptom_analysis.get('high_freq_symptom_phases'):
        hfp = symptom_analysis['high_freq_symptom_phases']
        hfp_text = "\n".join([
            f"  {x['phase']} - {x['symptom']} (频率 {int(x['frequency']*100)}%, {x['count']}/{x['phase_days']}天)"
            for x in hfp[:3]
        ])

    intervention_text = ""
    if symptom_analysis.get('intervention_effectiveness'):
        eff = symptom_analysis['intervention_effectiveness']
        sorted_eff = sorted(eff.items(), key=lambda x: x[1]['overall_score'], reverse=True)
        lines = []
        for name, stats in sorted_eff:
            mi = f"情绪+{stats['mood_improve']}" if stats.get('mood_improve', 0) and stats['mood_improve'] > 0 else "情绪无改善"
            ei = f"体力+{stats['energy_improve']}" if stats.get('energy_improve', 0) and stats['energy_improve'] > 0 else "体力无改善"
            lines.append(f"  {name}: 使用{stats['count']}次，{mi}，{ei}")
        intervention_text = "\n".join(lines)

    next_window_text = ""
    if symptom_analysis.get('next_cycle_symptom_windows'):
        next_window_text = "\n".join([f"  - {w}" for w in symptom_analysis['next_cycle_symptom_windows']])

    most_effective_text = "暂无数据"
    if symptom_analysis.get('most_effective_intervention'):
        mei = symptom_analysis['most_effective_intervention']
        mi = f"情绪+{mei[1]['mood_improve']}" if mei[1].get('mood_improve', 0) and mei[1]['mood_improve'] > 0 else ""
        ei = f"体力+{mei[1]['energy_improve']}" if mei[1].get('energy_improve', 0) and mei[1]['energy_improve'] > 0 else ""
        improve_str = "、".join([x for x in [mi, ei] if x]) or "有效"
        most_effective_text = f"{mei[0]}（{improve_str}）"

    lifestyle_summary = lifestyle_analysis.get('summary', {})
    ls_summary_text = (
        f"平均每日咖啡因: {lifestyle_summary.get('avg_caffeine', 0)} 杯\n"
        f"平均每日运动: {lifestyle_summary.get('avg_exercise', 0)} 分钟\n"
        f"平均每日屏幕时长: {lifestyle_summary.get('avg_screen', 0)} 小时"
    )

    alcohol_text = ""
    if lifestyle_summary.get('alcohol_dist'):
        ad = lifestyle_summary['alcohol_dist']
        alcohol_text = "\n".join([f"  {k}: {v}天" for k, v in sorted(ad.items(), key=lambda x: -x[1])])

    social_text = ""
    if lifestyle_summary.get('social_dist'):
        sd = lifestyle_summary['social_dist']
        social_text = "\n".join([f"  {k}: {v}天" for k, v in sorted(sd.items(), key=lambda x: -x[1])])

    medication_text = ""
    if lifestyle_summary.get('medication_dist'):
        md = lifestyle_summary['medication_dist']
        medication_text = "\n".join([f"  {k}: {v}天" for k, v in sorted(md.items(), key=lambda x: -x[1]) if k != '无'])

    triggers = lifestyle_analysis.get('triggers', {})
    trigger_text = ""
    for t in triggers.get('high_risk_triggers', [])[:5]:
        trigger_text += f"  [{t['severity']}风险] {t['insight']}\n"
    for t in triggers.get('positive_patterns', [])[:3]:
        trigger_text += f"  [正向] {t['insight']}\n"

    adjust_text = ""
    for aw in triggers.get('adjustment_windows', [])[:5]:
        adjust_text += f"  {aw['phase']} - {aw['suggestion']}（阈值: {aw['threshold']}, 影响: {aw['impact']}）\n"

    text = f"""个人健康摘要报告
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

=== 基本统计 ===
总记录天数: {summary['total_records']} 天
平均情绪评分: {summary['avg_mood']} / 5.0
平均体力等级: {summary['avg_energy']} / 4.0
平均睡眠时长: {summary['avg_sleep']} 小时
平均食欲指数: {summary['avg_appetite']} / 4.0

=== 生活方式概览 ===
{ls_summary_text}
饮酒天数分布:
{alcohol_text if alcohol_text else '  暂无数据'}
社交强度分布:
{social_text if social_text else '  暂无数据'}
用药情况（排除'无'）:
{medication_text if medication_text else '  无用药记录'}

=== 个人规律识别 ===
情绪最低阶段: {summary['patterns']['lowest_mood_phase']}
情绪最高阶段: {summary['patterns']['highest_mood_phase']}
精力最旺盛阶段: {summary['patterns']['highest_energy_phase']}

经前期情绪下降幅度: {summary['patterns']['pms_mood_drop']} 分
排卵期精力提升: +{summary['patterns']['ovulation_energy_boost']} 级
压力对情绪影响: -{summary['patterns']['stress_impact']} 分

最常见症状: {symptom_analysis.get('most_common_symptom', '暂无数据')}
高频症状阶段:
{hfp_text if hfp_text else '  暂无数据'}
最有效干预方式: {most_effective_text}
下周期重点关注症状窗口:
{next_window_text if next_window_text else '  暂无数据'}

=== 生活方式影响分析 ===
显著触发因素:
{trigger_text if trigger_text else '  暂无显著触发因素（建议增加数据量）'}

建议调整窗口:
{adjust_text if adjust_text else '  暂无调整建议'}

=== 症状频率统计 ===
{symptoms_text if symptoms_text else '  暂无症状记录'}

=== 干预效果评估 ===
{intervention_text if intervention_text else '  暂无干预记录'}

=== 周期预测 ===
平均周期长度: {summary['predictions']['avg_cycle_length']} 天
下次经期: {summary['predictions']['next_period_start']} ~ {summary['predictions']['next_period_end']}
排卵期: {summary['predictions']['next_ovulation']}
经前期开始: {summary['predictions']['pms_start']}

=== 异常周期汇总 ===
"""
    anomaly_stats = summary.get('anomaly_statistics', {})
    anomaly_result = summary.get('anomaly_result', {})
    medical_reminders = summary.get('medical_reminders', [])
    next_cycle_risk = summary.get('next_cycle_anomaly_risk', {})

    if anomaly_stats:
        text += f"记录周期总数: {anomaly_stats.get('total_cycles', 0)} 个\n"
        text += f"异常周期数: {anomaly_stats.get('abnormal_cycle_count', 0)} 个 ({anomaly_stats.get('abnormal_cycle_ratio', 0)}%)\n"
        text += f"高风险周期数: {anomaly_stats.get('high_risk_count', 0)} 个 ({anomaly_stats.get('high_risk_ratio', 0)}%)\n"
        text += f"平均周期长度: {anomaly_stats.get('avg_cycle_length', 0)} 天\n"
        text += f"平均经期长度: {anomaly_stats.get('avg_period_length', 0)} 天\n"

        type_dist = anomaly_stats.get('type_distribution', {})
        if type_dist:
            text += "\n异常类型分布:\n"
            for t, c in sorted(type_dist.items(), key=lambda x: -x[1]):
                text += f"  {t}: {c} 次\n"

    risk_patterns = anomaly_result.get('risk_patterns', [])
    if risk_patterns:
        text += "\n风险模式识别:\n"
        for p in risk_patterns[:5]:
            text += f"  [{p.get('severity', '中')}风险] {p.get('date', '')} - {p.get('description', '')}\n"
            if p.get('observation_window'):
                text += f"    建议: {p['observation_window']}\n"

    text += "\n=== 下周期异常风险预测 ===\n"
    if next_cycle_risk:
        text += f"整体风险等级: {next_cycle_risk.get('overall_risk', '低')} (评分 {next_cycle_risk.get('risk_score', 0)}/3.0)\n"
        risk_factors = next_cycle_risk.get('risk_factors', [])
        if risk_factors:
            text += "风险触发因素:\n"
            for rf in risk_factors:
                text += f"  - {rf}\n"
        text += f"\n建议观察窗口:\n{next_cycle_risk.get('observation_window', '暂无数据')}\n"
        suggestions = next_cycle_risk.get('suggestions', [])
        if suggestions:
            text += "\n健康建议:\n"
            for idx, s in enumerate(suggestions, 1):
                text += f"  {idx}. {s}\n"

    text += "\n=== 就医关注提醒 ===\n"
    if medical_reminders:
        for r in medical_reminders:
            text += f"[{r.get('priority', '常规')}] {r.get('title', '')}\n"
            text += f"  说明: {r.get('description', '')}\n"
            text += f"  行动建议: {r.get('action', '')}\n\n"
    else:
        text += "暂无就医提醒\n"

    cycle_summary = get_cycle_knowledge_summary(df) if df is not None and len(df) > 0 else {}
    cycle_knowledge = cycle_summary.get('cycle_knowledge', []) if cycle_summary else []
    next_themes = cycle_summary.get('next_cycle_themes', []) if cycle_summary else []
    user_stats = get_knowledge_statistics()

    text += "\n=== 本周期重点知识提醒 ===\n"
    if cycle_knowledge:
        for idx, k in enumerate(cycle_knowledge[:5], 1):
            text += f"  {idx}. [{k['theme']}] {k['title']}\n"
            text += f"     来源: {k.get('source', '权威医学指南')}\n"
    else:
        text += "  暂无周期重点知识（建议增加数据记录以获得更准确的推荐）\n"

    text += "\n=== 个性化照护建议来源 ===\n"
    text += "  本报告中的健康建议基于内置知识库自动匹配生成，参考资料包括：\n"
    text += "  - 《妇产科学》（人民卫生出版社，第9版）\n"
    text += "  - 《中国女性经期健康指南》（中华医学会妇产科学分会）\n"
    text += "  - 《ACOG Practice Bulletin: Premenstrual Syndrome》\n"
    text += "  - WHO Guidelines on Menstrual Health and Hygiene\n"
    text += "  匹配维度：经期阶段、症状标签、生活方式触发因素、异常风险等级、压力事件\n"
    text += f"  您已阅读知识库覆盖率: {user_stats.get('coverage_rate', 0):.1f}% "
    text += f"({user_stats.get('read_count', 0)}/{user_stats.get('total_knowledge', 0)}条)\n"

    text += "\n=== 下周期建议关注的科普主题 ===\n"
    if next_themes:
        for idx, t in enumerate(next_themes, 1):
            text += f"  {idx}. {t}\n"
    else:
        text += "  建议开始阅读知识库：经期护理、情绪管理、饮食营养等基础主题\n"

    text += """
=== 健康建议 ===
1. 在经前期注意情绪调节，建议增加运动和社交活动，减少咖啡因和屏幕时间
2. 排卵期精力充沛，适合安排重要工作和高强度运动
3. 压力事件对情绪影响显著，建议学习压力管理技巧
4. 保持规律作息，维持7-8小时睡眠有助于情绪稳定
5. 针对高风险触发因素，在对应阶段提前调整生活方式
6. 持续记录生活方式，系统识别更精准的个人专属规律
7. 如出现连续异常周期或高风险提醒，建议及时就医咨询
8. 记录出血量、疼痛等级、血块等信息有助于医生诊断
"""
    return text


def generate_report_text(df, summary):
    phase_stats = df.groupby('phase').agg({
        'mood_score': ['mean', 'std', 'min', 'max'],
        'energy_level': ['mean', 'std'],
        'sleep_hours': ['mean', 'std'],
        'appetite': ['mean', 'std']
    }).round(2)

    symptom_analysis = summary.get('symptom_analysis', {})
    lifestyle_analysis = summary.get('lifestyle_analysis', {})

    symptom_freq = get_symptom_frequency(df)
    sorted_symptoms = sorted(symptom_freq.items(), key=lambda x: x[1], reverse=True) if symptom_freq else []

    phase_symptom = get_symptom_by_phase(df)
    effectiveness = get_intervention_effectiveness(df)

    phase_dist = lifestyle_analysis.get('phase_distribution', {})
    triggers = lifestyle_analysis.get('triggers', {})
    lifestyle_sum = lifestyle_analysis.get('summary', {})

    text = f"""月经周期与情绪波动详细报告
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

=== 数据概览 ===
记录起始日期: {df['date'].min().strftime('%Y-%m-%d') if len(df) > 0 and pd.notna(df['date'].min()) else '暂无数据'}
记录结束日期: {df['date'].max().strftime('%Y-%m-%d') if len(df) > 0 and pd.notna(df['date'].max()) else '暂无数据'}
总记录天数: {len(df)} 天

=== 生活方式总体统计 ===
平均咖啡因摄入: {lifestyle_sum.get('avg_caffeine', 0)} 杯/天
平均运动时长: {lifestyle_sum.get('avg_exercise', 0)} 分钟/天
平均屏幕使用: {lifestyle_sum.get('avg_screen', 0)} 小时/天
"""

    if lifestyle_sum.get('alcohol_dist'):
        text += "饮酒情况分布:\n"
        for k, v in sorted(lifestyle_sum['alcohol_dist'].items(), key=lambda x: -x[1]):
            pct = round(v / len(df) * 100, 1)
            text += f"  {k}: {v}天 ({pct}%)\n"

    if lifestyle_sum.get('social_dist'):
        text += "社交强度分布:\n"
        for k, v in sorted(lifestyle_sum['social_dist'].items(), key=lambda x: -x[1]):
            pct = round(v / len(df) * 100, 1)
            text += f"  {k}: {v}天 ({pct}%)\n"

    if lifestyle_sum.get('medication_dist'):
        text += "用药情况分布:\n"
        for k, v in sorted(lifestyle_sum['medication_dist'].items(), key=lambda x: -x[1]):
            pct = round(v / len(df) * 100, 1)
            text += f"  {k}: {v}天 ({pct}%)\n"

    text += f"""
=== 各阶段详细统计 ===
"""
    for phase in PHASE_OPTIONS[:-1]:
        if phase in phase_stats.index:
            stats = phase_stats.loc[phase]
            text += f"""
--- {phase} ---
平均情绪: {stats[('mood_score', 'mean')]} ± {stats[('mood_score', 'std')]}
情绪范围: {stats[('mood_score', 'min')]} - {stats[('mood_score', 'max')]}
平均体力: {stats[('energy_level', 'mean')]} ± {stats[('energy_level', 'std')]}
平均睡眠: {stats[('sleep_hours', 'mean')]} ± {stats[('sleep_hours', 'std')]} 小时
平均食欲: {stats[('appetite', 'mean')]} ± {stats[('appetite', 'std')]}
"""
            if phase in phase_dist:
                pd_ = phase_dist[phase]
                text += f"平均咖啡因: {pd_.get('avg_caffeine', 0)}杯 | 平均运动: {pd_.get('avg_exercise', 0)}分钟\n"
                text += f"平均屏幕: {pd_.get('avg_screen', 0)}小时 | 样本量: {pd_.get('sample_count', 0)}天\n"

    text += f"""
=== 季节影响分析 ===
"""
    season_stats = df.groupby('season')['mood_score'].agg(['mean', 'count']).round(2)
    for season in ['春季', '夏季', '秋季', '冬季']:
        if season in season_stats.index:
            text += f"{season}: 平均情绪 {season_stats.loc[season, 'mean']} (共{season_stats.loc[season, 'count']}天)\n"

    text += f"""
=== 压力影响分析 ===
有压力事件天数: {len(df[df['stress_event'] == True])} 天
无压力事件天数: {len(df[df['stress_event'] == False])} 天
压力日平均情绪: {df[df['stress_event'] == True]['mood_score'].mean():.2f}
无压力日平均情绪: {df[df['stress_event'] == False]['mood_score'].mean():.2f}
"""

    if triggers.get('high_risk_triggers') or triggers.get('positive_patterns'):
        text += f"""
=== 生活方式触发因素深度分析 ===
高风险触发因素（按影响幅度排序）:
"""
        for idx, t in enumerate(triggers.get('high_risk_triggers', [])[:8], 1):
            text += f"  {idx}. [{t['severity']}] {t['insight']}\n"
            text += f"     阈值: {t['threshold']} | 影响值: {t['impact_value']} | 关联: {t['impact']}\n"

        if triggers.get('positive_patterns'):
            text += "\n正向促进规律:\n"
            for idx, t in enumerate(triggers.get('positive_patterns', []), 1):
                text += f"  {idx}. {t['insight']}\n"

        if triggers.get('adjustment_windows'):
            text += "\n建议调整窗口与行动:\n"
            for idx, aw in enumerate(triggers.get('adjustment_windows', []), 1):
                text += f"  {idx}. {aw['phase']}: {aw['suggestion']}\n"

    text += f"""
=== 症状频率统计 ===
"""
    if sorted_symptoms:
        for name, count in sorted_symptoms:
            pct = round(count / len(df) * 100, 1)
            text += f"{name}: {count} 次 ({pct}% 的天数)\n"
    else:
        text += "暂无症状记录\n"

    text += f"""
=== 症状-周期阶段分布 ===
"""
    phases = [p for p in PHASE_OPTIONS if p != '未知']
    for phase in phases:
        phase_data = phase_symptom.get(phase, {})
        phase_df = df[df['phase'] == phase]
        phase_days = len(phase_df)
        if phase_days == 0:
            continue
        phase_symptoms = [(k, v) for k, v in phase_data.items() if v > 0]
        if phase_symptoms:
            text += f"\n--- {phase} (共{phase_days}天) ---\n"
            for name, count in sorted(phase_symptoms, key=lambda x: x[1], reverse=True):
                pct = round(count / phase_days * 100, 1)
                text += f"  {name}: {count}次 ({pct}%)\n"

    text += f"""
=== 干预效果评估 ===
"""
    if effectiveness:
        sorted_eff = sorted(effectiveness.items(), key=lambda x: x[1]['overall_score'], reverse=True)
        for name, stats in sorted_eff:
            mi = f"+{stats['mood_improve']}" if stats.get('mood_improve') is not None and stats['mood_improve'] > 0 else (f"{stats['mood_improve']}" if stats.get('mood_improve') is not None else "N/A")
            ei = f"+{stats['energy_improve']}" if stats.get('energy_improve') is not None and stats['energy_improve'] > 0 else (f"{stats['energy_improve']}" if stats.get('energy_improve') is not None else "N/A")
            text += f"{name}: 使用{stats['count']}次，情绪改善{mi}，体力改善{ei}\n"
    else:
        text += "暂无干预记录\n"

    text += f"""
=== 个人规律识别（症状与干预） ===
最常见症状: {symptom_analysis.get('most_common_symptom', '暂无数据')}
"""

    if symptom_analysis.get('high_freq_symptom_phases'):
        text += "高频症状阶段:\n"
        for hfp in symptom_analysis['high_freq_symptom_phases'][:3]:
            text += f"  {hfp['phase']} - {hfp['symptom']} (频率{int(hfp['frequency']*100)}%)\n"

    if symptom_analysis.get('most_effective_intervention'):
        mei = symptom_analysis['most_effective_intervention']
        mi = f"情绪+{mei[1]['mood_improve']}" if mei[1].get('mood_improve') and mei[1]['mood_improve'] > 0 else ""
        ei = f"体力+{mei[1]['energy_improve']}" if mei[1].get('energy_improve') and mei[1]['energy_improve'] > 0 else ""
        improve_str = "、".join([x for x in [mi, ei] if x]) or "有效"
        text += f"最有效干预方式: {mei[0]} ({improve_str})\n"

    if symptom_analysis.get('next_cycle_symptom_windows'):
        text += "下周期重点关注症状窗口:\n"
        for w in symptom_analysis['next_cycle_symptom_windows']:
            text += f"  - {w}\n"

    predictions = summary.get('predictions', {})
    anomaly_stats = summary.get('anomaly_statistics', {})
    anomaly_result = summary.get('anomaly_result', {})
    medical_reminders = summary.get('medical_reminders', [])
    next_cycle_risk = summary.get('next_cycle_anomaly_risk', {})

    text += f"""
=== 周期预测 ===
平均周期长度: {predictions.get('avg_cycle_length', 'N/A')} 天
下次经期: {predictions.get('next_period_start', 'N/A')} ~ {predictions.get('next_period_end', 'N/A')}
排卵期: {predictions.get('next_ovulation', 'N/A')}
经前期开始: {predictions.get('pms_start', 'N/A')}
"""
    if predictions.get('lifestyle_risk_reminders'):
        text += "下周期生活方式风险提醒:\n"
        for r in predictions['lifestyle_risk_reminders']:
            text += f"  [{r['phase']}] {r['window']}: {r['warning']}\n"

    text += f"""
=== 异常周期汇总分析 ===
"""
    if anomaly_stats:
        text += f"记录周期总数: {anomaly_stats.get('total_cycles', 0)} 个\n"
        text += f"异常周期数: {anomaly_stats.get('abnormal_cycle_count', 0)} 个\n"
        text += f"异常周期占比: {anomaly_stats.get('abnormal_cycle_ratio', 0)}%\n"
        text += f"高风险周期数: {anomaly_stats.get('high_risk_count', 0)} 个\n"
        text += f"高风险周期占比: {anomaly_stats.get('high_risk_ratio', 0)}%\n"
        text += f"正常周期数: {anomaly_stats.get('normal_cycle_count', 0)} 个\n"
        text += f"平均周期长度: {anomaly_stats.get('avg_cycle_length', 0)} 天\n"
        text += f"平均经期长度: {anomaly_stats.get('avg_period_length', 0)} 天\n"

        type_dist = anomaly_stats.get('type_distribution', {})
        if type_dist:
            text += "\n异常事件类型分布:\n"
            for t, c in sorted(type_dist.items(), key=lambda x: -x[1]):
                text += f"  {t}: {c} 次\n"

    cycles = anomaly_result.get('cycles', [])
    if cycles:
        text += "\n各周期异常详情:\n"
        for idx, c in enumerate(cycles, 1):
            start_date = c['start_date'].strftime('%Y-%m-%d') if hasattr(c['start_date'], 'strftime') else str(c['start_date'])
            text += f"\n第{idx}周期 ({start_date}开始):\n"
            text += f"  风险等级: {c.get('risk_level', '低')}\n"
            text += f"  周期长度: {c.get('cycle_length', 'N/A')}天 | 经期长度: {c.get('period_length', 'N/A')}天\n"
            text += f"  最高疼痛: {c.get('max_pain', 'N/A')} | 最大出血量: {c.get('max_bleeding', 'N/A')}\n"
            text += f"  是否有血块: {'是' if c.get('has_clots') else '否'} | 止痛药无效天数: {c.get('painkiller_ineffective_days', 0)}\n"
            text += f"  低情绪天数: {c.get('low_mood_days', 0)} | 高疼痛天数: {c.get('high_pain_days', 0)}\n"
            text += f"  压力事件天数: {c.get('stress_days', 0)} | 失眠天数: {c.get('insomnia_days', 0)}\n"
            anomalies = c.get('anomalies', [])
            if anomalies:
                text += "  异常事件:\n"
                for a in anomalies:
                    text += f"    - [{a.get('severity', '中')}] {a.get('type', '')}: {a.get('description', '')}\n"

    risk_patterns = anomaly_result.get('risk_patterns', [])
    if risk_patterns:
        text += "\n=== 风险触发条件识别 ===\n"
        for p in risk_patterns:
            text += f"[{p.get('severity', '中')}风险] {p.get('type', '')}\n"
            text += f"  发生时间: {p.get('date', '')}\n"
            text += f"  详细描述: {p.get('description', '')}\n"
            if p.get('observation_window'):
                text += f"  建议观察: {p['observation_window']}\n"

    text += "\n=== 下周期异常风险预测 ===\n"
    if next_cycle_risk:
        text += f"整体风险等级: {next_cycle_risk.get('overall_risk', '低')}\n"
        text += f"风险评分: {next_cycle_risk.get('risk_score', 0)} / 3.0\n"
        risk_factors = next_cycle_risk.get('risk_factors', [])
        if risk_factors:
            text += "风险触发因素:\n"
            for rf in risk_factors:
                text += f"  - {rf}\n"
        text += f"\n建议观察窗口:\n{next_cycle_risk.get('observation_window', '暂无数据')}\n"
        suggestions = next_cycle_risk.get('suggestions', [])
        if suggestions:
            text += "\n建议观察记录与健康建议:\n"
            for idx, s in enumerate(suggestions, 1):
                text += f"  {idx}. {s}\n"

    text += "\n=== 就医关注提醒 ===\n"
    if medical_reminders:
        for r in medical_reminders:
            text += f"\n[{r.get('priority', '常规')}优先级] {r.get('title', '')}\n"
            text += f"  说明: {r.get('description', '')}\n"
            text += f"  建议行动: {r.get('action', '')}\n"
    else:
        text += "暂无就医提醒，周期状况良好\n"

    cycle_summary = get_cycle_knowledge_summary(df) if df is not None and len(df) > 0 else {}
    cycle_knowledge = cycle_summary.get('cycle_knowledge', []) if cycle_summary else []
    next_themes = cycle_summary.get('next_cycle_themes', []) if cycle_summary else []
    user_stats = get_knowledge_statistics()

    text += "\n=== 本周期重点知识提醒 ===\n"
    if cycle_knowledge:
        for idx, k in enumerate(cycle_knowledge[:8], 1):
            text += f"  {idx}. [{k['theme']}] {k['title']}\n"
            text += f"     摘要: {k.get('summary', '')[:80]}...\n"
            text += f"     来源: {k.get('source', '权威医学指南')}\n"
    else:
        text += "  暂无周期重点知识（建议增加数据记录以获得更准确的推荐）\n"

    text += "\n=== 个性化照护建议来源 ===\n"
    text += "  本报告中的健康建议基于内置知识库自动匹配生成，参考资料包括：\n"
    text += "  - 《妇产科学》（人民卫生出版社，第9版）\n"
    text += "  - 《中国女性经期健康指南》（中华医学会妇产科学分会）\n"
    text += "  - 《ACOG Practice Bulletin: Premenstrual Syndrome》\n"
    text += "  - WHO Guidelines on Menstrual Health and Hygiene\n"
    text += "  匹配维度：经期阶段、症状标签、生活方式触发因素、异常风险等级、压力事件\n"
    text += f"  您已阅读知识库覆盖率: {user_stats.get('coverage_rate', 0):.1f}% "
    text += f"({user_stats.get('read_count', 0)}/{user_stats.get('total_knowledge', 0)}条)\n"

    text += "\n=== 下周期建议关注的科普主题 ===\n"
    if next_themes:
        for idx, t in enumerate(next_themes, 1):
            themed_knowledge = get_knowledge_by_theme(t)
            if themed_knowledge:
                text += f"  {idx}. {t}（共{len(themed_knowledge)}篇知识）\n"
                for k in themed_knowledge[:2]:
                    text += f"       - {k['title']}\n"
            else:
                text += f"  {idx}. {t}\n"
    else:
        text += "  建议开始阅读知识库：经期护理、情绪管理、饮食营养等基础主题\n"

    text += """

=== 健康建议 ===
1. 在经前期（经期前7天）注意情绪调节，减少咖啡因摄入，避免饮酒，增加轻度社交
2. 排卵期精力充沛，适合安排重要工作、学习和较大量的运动计划
3. 压力事件对情绪影响显著，建议学习冥想、深呼吸等压力管理技巧
4. 保持规律作息，每晚7-8小时睡眠有助于情绪稳定，屏幕时间睡前1小时尽量减少
5. 针对高风险触发因素阶段，提前调整生活方式（如经前期限制咖啡因<2杯）
6. 优先使用评估效果较好的干预方式，持续优化个人健康方案
7. 持续记录生活方式数据（≥3个周期），规律识别将更加精准和个性化
8. 记录出血量、疼痛等级、血块等信息有助于医生更准确地诊断
9. 如出现连续2个以上高风险周期，或存在大量出血、剧烈疼痛等情况，请及时就医
10. 建议每年进行一次常规妇科检查，携带本报告与医生充分沟通
"""
    return text


@callback(
    Output('knowledge-data-store', 'data'),
    Input({'type': 'knowledge-read-btn', 'index': ALL}, 'n_clicks'),
    prevent_initial_call=True
)
def handle_mark_read(n_clicks_list):
    triggered = ctx.triggered_id
    if triggered and isinstance(triggered, dict) and triggered.get('type') == 'knowledge-read-btn':
        kid = triggered.get('index')
        if kid:
            mark_knowledge_read(kid)
    return {'version': int(datetime.now().timestamp())}


@callback(
    Output('knowledge-data-store', 'data', allow_duplicate=True),
    Input({'type': 'knowledge-fav-btn', 'index': ALL}, 'n_clicks'),
    prevent_initial_call=True
)
def handle_mark_favorite(n_clicks_list):
    triggered = ctx.triggered_id
    if triggered and isinstance(triggered, dict) and triggered.get('type') == 'knowledge-fav-btn':
        kid = triggered.get('index')
        if kid:
            mark_knowledge_favorite(kid)
    return {'version': int(datetime.now().timestamp())}


@callback(
    Output({'type': 'knowledge-collapse', 'index': MATCH}, 'is_open'),
    Input({'type': 'knowledge-toggle-btn', 'index': MATCH}, 'n_clicks'),
    State({'type': 'knowledge-collapse', 'index': MATCH}, 'is_open'),
    prevent_initial_call=True
)
def toggle_knowledge_collapse(n_clicks, is_open):
    if n_clicks:
        return not is_open
    return is_open


if __name__ == '__main__':
    app.run_server(debug=False, host='0.0.0.0', port=9605)
