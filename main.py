import dash
from dash import dcc, html, Input, Output, dash_table
import pandas as pd
import plotly.graph_objects as go

data = {
    'Month': ['Січ', 'Лют', 'Бер', 'Квіт', 'Трав', 'Черв'],
    'Approval_Rate': [0.50, 0.48, 0.42, 0.40, 0.45, 0.52],
    'Default_Risk': [0.02, 0.02, 0.04, 0.05, 0.03, 0.02],
    'Proc_Time': [40, 38, 35, 32, 30, 28],
    'Salary_Index': [12000, 11500, 10800, 11000, 12500, 13000]
}
df_base = pd.DataFrame(data)

app = dash.Dash(__name__)

app.layout = html.Div(style={'fontFamily': 'sans-serif', 'padding': '20px', 'backgroundColor': '#f9f9f9'}, children=[
    html.H1("Моделювання БП: Кредитування фізичних осіб", style={'textAlign': 'center', 'color': '#2c3e50'}),
    html.P("Лабораторна робота №1 - Ідентифікація та аналіз", style={'textAlign': 'center'}),

    html.Hr(),

    html.Div(style={'display': 'flex', 'gap': '20px'}, children=[
        html.Div(style={'flex': '1', 'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px',
                        'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}, children=[
            html.H3("Гнучкі налаштування ваг (KPI)"),

            html.Label("Вага Approval Rate (Схвалення):"),
            dcc.Slider(id='w-approval', min=0, max=1, step=0.1, value=0.3,
                       marks={i / 10: str(i / 10) for i in range(11)}),

            html.Label("Вага Default Risk (Ризик):", style={'marginTop': '20px', 'display': 'block'}),
            dcc.Slider(id='w-risk', min=0, max=1, step=0.1, value=0.3, marks={i / 10: str(i / 10) for i in range(11)}),

            html.Label("Вага Processing Time (Швидкість):", style={'marginTop': '20px', 'display': 'block'}),
            dcc.Slider(id='w-time', min=0, max=1, step=0.1, value=0.2, marks={i / 10: str(i / 10) for i in range(11)}),

            html.Label("Вага Salary Index (Соціальний фон):", style={'marginTop': '20px', 'display': 'block'}),
            dcc.Slider(id='w-social', min=0, max=1, step=0.1, value=0.2,
                       marks={i / 10: str(i / 10) for i in range(11)}),

            html.Div(id='weight-warning', style={'marginTop': '20px', 'color': 'red', 'fontWeight': 'bold'})
        ]),

        html.Div(style={'flex': '2'}, children=[
            dcc.Graph(id='efficiency-chart'),
            html.Div(style={'marginTop': '20px'}, children=[
                dash_table.DataTable(
                    id='data-table',
                    columns=[{"name": i, "id": i} for i in df_base.columns] + [
                        {"name": "Ефективність", "id": "Efficiency"}],
                    style_table={'overflowX': 'auto'},
                    style_cell={'textAlign': 'center', 'padding': '10px'},
                    style_header={'backgroundColor': '#2c3e50', 'color': 'white', 'fontWeight': 'bold'}
                )
            ])
        ])
    ])
])


@app.callback(
    [Output('efficiency-chart', 'figure'),
     Output('data-table', 'data'),
     Output('weight-warning', 'children')],
    [Input('w-approval', 'value'),
     Input('w-risk', 'value'),
     Input('w-time', 'value'),
     Input('w-social', 'value')]
)
def update_model(w1, w2, w3, w4):
    total_w = w1 + w2 + w3 + w4
    warning = "" if round(total_w, 1) == 1.0 else f"Увага! Сума ваг = {round(total_w, 1)}. Рекомендовано 1.0"

    df = df_base.copy()

    df['n_AR'] = df['Approval_Rate'] / df['Approval_Rate'].max()
    df['n_DR'] = df['Default_Risk'].min() / df['Default_Risk']
    df['n_PT'] = df['Proc_Time'].min() / df['Proc_Time']
    df['n_SI'] = df['Salary_Index'] / df['Salary_Index'].max()

    df['Efficiency'] = (df['n_AR'] * w1 + df['n_DR'] * w2 + df['n_PT'] * w3 + df['n_SI'] * w4).round(3)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['Month'], y=df['Efficiency'], mode='lines+markers', name='Інтегральна ефективність',
                             line=dict(color='#3498db', width=4), marker=dict(size=10)))
    fig.add_trace(
        go.Bar(x=df['Month'], y=df['Salary_Index'] / df['Salary_Index'].max() * 0.5, name='Фон зарплати (норм.)',
               opacity=0.3))

    fig.update_layout(title="Динаміка моделювання бізнес-процесу", xaxis_title="Місяць",
                      yaxis_title="Індекс ефективності")

    return fig, df.to_dict('records'), warning


if __name__ == '__main__':
    app.run(debug=True)