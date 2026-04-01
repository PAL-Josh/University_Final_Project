from dash import dcc, html
import dash_bootstrap_components as dbc


def _kpi_card(card_id, title, icon):
    return dbc.Card(
        dbc.CardBody([
            html.H6(f"{icon} {title}", className="text-muted"),
            html.H3(id=card_id),
        ]),
        className="mb-3"
    )


def _graph_card(title, graph_id):
    return dbc.Card(
        dbc.CardBody([
            html.H6(title, className="text-muted"),
            dcc.Graph(id=graph_id, config={"displayModeBar": False})
        ]),
        className="mb-3"
    )


def build_layout():
    return html.Div([   # ✅ THIS FIXES YOUR ERROR

        dcc.Interval(id="refresh", interval=3000),

        dbc.Container(fluid=True, children=[

            dbc.Row([

                # SIDEBAR
                dbc.Col([
                    html.H4("🔋 Battery Dashboard"),
                    dcc.Dropdown(id="battery-selector", clearable=False),

                    dbc.Button("Download CSV", id="download-btn", className="mt-3 w-100"),
                    dcc.Download(id="download-data"),

                    html.Div(id="alert-box", className="mt-3")

                ], width=2),

                # MAIN CONTENT
                dbc.Col([

                    dbc.Row([
                        dbc.Col(_kpi_card("kpi-soh", "SOH", "💚")),
                        dbc.Col(_kpi_card("kpi-capacity", "Capacity", "⚡")),
                        dbc.Col(_kpi_card("kpi-cycles", "Cycles", "🔁")),
                        dbc.Col(_kpi_card("kpi-resistance", "Resistance", "📡")),
                    ]),

                    dbc.Row([
                        dbc.Col(_graph_card("Battery Health", "battery-icon-chart")),
                        dbc.Col(_graph_card("Fleet Overview", "fleet-gauge-chart")),
                    ]),

                    dbc.Row([
                        dbc.Col(_graph_card("SOH Trend", "soh-trend-chart")),
                        dbc.Col(_graph_card("Prediction", "prediction-chart")),
                    ]),

                    dbc.Row([
                        dbc.Col(_graph_card("Capacity", "capacity-chart")),
                        dbc.Col(_graph_card("Resistance", "resistance-chart")),
                    ]),

                    dbc.Row([
                        dbc.Col(_graph_card("Temperature", "temperature-chart")),
                    ])

                ], width=10)

            ])

        ])
    ])