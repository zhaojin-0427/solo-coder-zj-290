import dash
from dash import dcc, html, Input, Output, State, callback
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
    get_season, get_symptom_frequency, get_symptom_by_phase,
    get_intervention_effectiveness, get_symptom_analysis, parse_list_field,
    get_lifestyle_analysis, get_lifestyle_correlation_matrix,
    get_lifestyle_phase_distribution, detect_lifestyle_triggers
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


def create_prediction_card(predictions):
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
            html.Div(lifestyle_alerts)
        ])
    ], className="h-100")

    return card


def create_patterns_card(patterns, symptom_analysis=None, lifestyle_analysis=None):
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
            html.Div(lifestyle_section) if lifestyle_section else None
        ])
    ], className="h-100")

    return card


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
    html.Div(id='save-status', className="mt-3")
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
    ], className="g-0")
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
    prevent_initial_call=False
)
def update_dashboard(n_clicks, cycle_range, season, stress_filter,
                     filter_phases, filter_symptoms,
                     filter_caffeine, filter_exercise,
                     filter_alcohol, filter_medication,
                     filter_screen, filter_social,
                     rec_date, rec_phase, rec_mood, rec_energy, rec_appetite, rec_sleep, rec_stress,
                     rec_symptoms, rec_interventions,
                     rec_caffeine, rec_exercise, rec_alcohol, rec_medication, rec_screen, rec_social):
    ctx = dash.callback_context
    triggered = ctx.triggered[0]['prop_id'].split('.')[0] if ctx.triggered else None

    status = None

    if triggered == 'save-record-btn' and n_clicks:
        mood_idx = min(int(round(rec_mood)), 5)
        energy_idx = min(int(round(rec_energy)), 4)
        appetite_idx = min(int(round(rec_appetite)), 4)

        date_obj = datetime.strptime(rec_date, '%Y-%m-%d')
        season_val = get_season(date_obj)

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
            'social_intensity': rec_social if rec_social else '轻度'
        }

        save_record(record)
        status = dbc.Alert("记录保存成功！", color="success", dismissable=True, duration=3000)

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
        social_options=social_opts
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

    calendar = create_risk_calendar(predictions)
    pred_card = create_prediction_card(predictions)
    pattern_card = create_patterns_card(patterns, symptom_analysis, lifestyle_analysis)

    return status, mood_fig, energy_fig, appetite_fig, calendar, pred_card, pattern_card, \
        symptom_freq_fig, symptom_phase_fig, intervention_fig, \
        corr_fig, esm_fig, hrt_fig, pl_fig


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
        content = generate_summary_text(summary)
        return dict(content=content, filename='个人健康摘要.txt', type='text/plain')

    elif triggered == 'export-report':
        content = generate_report_text(df, summary)
        return dict(content=content, filename='周期详细报告.txt', type='text/plain')

    return None


def generate_summary_text(summary):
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

=== 健康建议 ===
1. 在经前期注意情绪调节，建议增加运动和社交活动，减少咖啡因和屏幕时间
2. 排卵期精力充沛，适合安排重要工作和高强度运动
3. 压力事件对情绪影响显著，建议学习压力管理技巧
4. 保持规律作息，维持7-8小时睡眠有助于情绪稳定
5. 针对高风险触发因素，在对应阶段提前调整生活方式
6. 持续记录生活方式，系统识别更精准的个人专属规律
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
=== 健康建议 ===
1. 在经前期（经期前7天）注意情绪调节，减少咖啡因摄入，避免饮酒，增加轻度社交
2. 排卵期精力充沛，适合安排重要工作、学习和较大量的运动计划
3. 压力事件对情绪影响显著，建议学习冥想、深呼吸等压力管理技巧
4. 保持规律作息，每晚7-8小时睡眠有助于情绪稳定，屏幕时间睡前1小时尽量减少
5. 针对高风险触发因素阶段，提前调整生活方式（如经前期限制咖啡因<2杯）
6. 优先使用评估效果较好的干预方式，持续优化个人健康方案
7. 持续记录生活方式数据（≥3个周期），规律识别将更加精准和个性化
"""
    return text


if __name__ == '__main__':
    app.run_server(debug=False, host='0.0.0.0', port=9605)
