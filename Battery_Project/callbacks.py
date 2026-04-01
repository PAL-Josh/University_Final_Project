from dash import Input, Output, State, dcc, no_update
import dash_bootstrap_components as dbc

from database import DatabaseManager
from analytics import readings_to_dataframe, get_fleet_summary
from charts import *

db = DatabaseManager()


def register_callbacks(app):

    # 🔋 Load batteries (FIXED - preserves selection)
    @app.callback(
        Output("battery-selector", "options"),
        Output("battery-selector", "value"),
        Input("refresh", "n_intervals"),
        State("battery-selector", "value")
    )
    def load_batteries(_, current_value):
        bats = db.get_all_batteries()
        options = [{"label": b["label"], "value": b["battery_id"]} for b in bats]

        if not options:
            return [], None

        values = [o["value"] for o in options]

        # ✅ KEEP CURRENT SELECTION
        if current_value in values:
            return options, no_update

        return options, values[0]


    # 📊 Dashboard update
    @app.callback(
        Output("soh-trend-chart", "figure"),
        Output("prediction-chart", "figure"),
        Output("capacity-chart", "figure"),
        Output("resistance-chart", "figure"),
        Output("temperature-chart", "figure"),
        Output("fleet-gauge-chart", "figure"),
        Output("battery-icon-chart", "figure"),

        Output("kpi-soh", "children"),
        Output("kpi-capacity", "children"),
        Output("kpi-cycles", "children"),
        Output("kpi-resistance", "children"),

        Output("alert-box", "children"),

        Input("battery-selector", "value")
    )
    def update_dashboard(battery_id):

        readings = db.get_all_readings()
        df = readings_to_dataframe(readings)
        fleet = get_fleet_summary(readings)

        df_filtered = df[df["battery_id"] == battery_id]
        summary = next((f for f in fleet if f["battery_id"] == battery_id), {})

        # 🔢 ROUND VALUES
        soh = round(summary.get("latest_soh", 0))
        capacity = round(summary.get("current_capacity_mah", 0))
        cycles = int(summary.get("cycle_count", 0))
        resistance = round(summary.get("internal_resistance_mohm", 0))

        # 🚨 ALERT SYSTEM
        alert = ""
        if soh < 70:
            alert = dbc.Alert("⚠️ Battery health is low", color="danger")

        return (
            make_soh_trend_chart(df_filtered),
            make_prediction_chart(df_filtered),
            make_capacity_chart(df_filtered),
            make_resistance_chart(df_filtered),
            make_temperature_chart(df_filtered),
            make_fleet_gauge(fleet),
            make_battery_icon_figure(summary),

            f"{soh}%",
            f"{capacity} mAh",
            cycles,
            f"{resistance} mΩ",

            alert
        )


    # 📥 EXPORT CSV
    @app.callback(
        Output("download-data", "data"),
        Input("download-btn", "n_clicks"),
        prevent_initial_call=True
    )
    def download_data(n):
        df = readings_to_dataframe(db.get_all_readings())
        return dcc.send_data_frame(df.to_csv, "battery_data.csv")