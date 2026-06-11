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
    get_season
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
            ])
        ])
    ], className="h-100")

    return card


def create_patterns_card(patterns):
    pms_drop = f"{patterns['pms_mood_drop']} 分" if patterns['pms_mood_drop'] is not None else "暂无数据"
    ovulation_boost = f"+{patterns['ovulation_energy_boost']} 级" if patterns['ovulation_energy_boost'] is not None else "暂无数据"
    stress_impact = f"-{patterns['stress_impact']} 分" if patterns['stress_impact'] is not None else "暂无对比数据"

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
            ])
        ])
    ], className="h-100")

    return card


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
                ], className="mb-4"),
                dbc.Button(
                    "保存记录",
                    id='save-record-btn',
                    color='primary',
                    className='w-100'
                )
            ])
        ])
    ]),
    html.Div(id='save-status', className="mt-3")
], xs=12, md=4, lg=3, className="bg-light p-4 sidebar-col")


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
        ], className="mb-4 g-3")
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
    Input('save-record-btn', 'n_clicks'),
    Input('filter-cycle-length', 'value'),
    Input('filter-season', 'value'),
    Input('filter-stress', 'value'),
    State('record-date', 'date'),
    State('record-phase', 'value'),
    State('record-mood', 'value'),
    State('record-energy', 'value'),
    State('record-appetite', 'value'),
    State('record-sleep', 'value'),
    State('record-stress', 'value'),
    prevent_initial_call=False
)
def update_dashboard(n_clicks, cycle_range, season, stress_filter,
                     rec_date, rec_phase, rec_mood, rec_energy, rec_appetite, rec_sleep, rec_stress):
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
            'season': season_val
        }

        save_record(record)
        status = dbc.Alert("记录保存成功！", color="success", dismissable=True, duration=3000)

    df = get_data()

    seasons = None
    if season and season != 'all':
        seasons = [season]

    stress_only = len(stress_filter) > 0 if stress_filter else False

    filtered_df = filter_data(
        df,
        cycle_length_range=cycle_range if cycle_range != [21, 35] else None,
        seasons=seasons,
        stress_only=stress_only
    )

    if len(filtered_df) < 2:
        filtered_df = df

    mood_fig = create_mood_cycle_chart(filtered_df)
    energy_fig = create_energy_chart(filtered_df)
    appetite_fig = create_appetite_heatmap(filtered_df)

    predictions = predict_next_cycle(df)
    patterns = detect_patterns(filtered_df)

    calendar = create_risk_calendar(predictions)
    pred_card = create_prediction_card(predictions)
    pattern_card = create_patterns_card(patterns)

    return status, mood_fig, energy_fig, appetite_fig, calendar, pred_card, pattern_card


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
    text = f"""个人健康摘要报告
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

=== 基本统计 ===
总记录天数: {summary['total_records']} 天
平均情绪评分: {summary['avg_mood']} / 5.0
平均体力等级: {summary['avg_energy']} / 4.0
平均睡眠时长: {summary['avg_sleep']} 小时
平均食欲指数: {summary['avg_appetite']} / 4.0

=== 个人规律识别 ===
情绪最低阶段: {summary['patterns']['lowest_mood_phase']}
情绪最高阶段: {summary['patterns']['highest_mood_phase']}
精力最旺盛阶段: {summary['patterns']['highest_energy_phase']}

经前期情绪下降幅度: {summary['patterns']['pms_mood_drop']} 分
排卵期精力提升: +{summary['patterns']['ovulation_energy_boost']} 级
压力对情绪影响: -{summary['patterns']['stress_impact']} 分

=== 周期预测 ===
平均周期长度: {summary['predictions']['avg_cycle_length']} 天
下次经期: {summary['predictions']['next_period_start']} ~ {summary['predictions']['next_period_end']}
排卵期: {summary['predictions']['next_ovulation']}
经前期开始: {summary['predictions']['pms_start']}

=== 健康建议 ===
1. 在经前期注意情绪调节，建议增加运动和社交活动
2. 排卵期精力充沛，适合安排重要工作和活动
3. 压力事件对情绪影响显著，建议学习压力管理技巧
4. 保持规律作息，维持充足睡眠
"""
    return text


def generate_report_text(df, summary):
    phase_stats = df.groupby('phase').agg({
        'mood_score': ['mean', 'std', 'min', 'max'],
        'energy_level': ['mean', 'std'],
        'sleep_hours': ['mean', 'std'],
        'appetite': ['mean', 'std']
    }).round(2)

    text = f"""月经周期与情绪波动详细报告
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

=== 数据概览 ===
记录起始日期: {df['date'].min().strftime('%Y-%m-%d')}
记录结束日期: {df['date'].max().strftime('%Y-%m-%d')}
总记录天数: {len(df)} 天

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

=== 周期预测 ===
平均周期长度: {summary['predictions']['avg_cycle_length']} 天
下次经期: {summary['predictions']['next_period_start']} ~ {summary['predictions']['next_period_end']}
排卵期: {summary['predictions']['next_ovulation']}
经前期开始: {summary['predictions']['pms_start']}

=== 健康建议 ===
1. 在经前期（经期前7天）注意情绪调节，建议增加轻度运动和社交活动
2. 排卵期精力充沛，适合安排重要工作、学习和运动计划
3. 压力事件对情绪影响显著，建议学习冥想、深呼吸等压力管理技巧
4. 保持规律作息，每晚7-8小时睡眠有助于情绪稳定
5. 记录饮食与运动，进一步探索生活方式对周期的影响
"""
    return text


if __name__ == '__main__':
    app.run_server(debug=False, host='0.0.0.0', port=9605)
