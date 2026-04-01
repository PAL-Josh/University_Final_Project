import plotly.graph_objects as go
import numpy as np


def _base(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0d1117",
        plot_bgcolor="#0d1117",
        transition_duration=500,
        margin=dict(l=20, r=20, t=40, b=20),
        font=dict(family="Arial", size=12)
    )
    return fig


# 🔮 PREDICTION GRAPH
def make_prediction_chart(df):
    if df.empty:
        return go.Figure()

    x = df["cycle_count"]
    y = df["soh_pct"]

    # polynomial fit
    coeffs = np.polyfit(x, y, 2)

    future_x = np.linspace(x.max(), x.max() + 200, 100)
    future_y = np.polyval(coeffs, future_x)

    fig = go.Figure()

    # real data
    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode="lines",
        name="Actual",
        line=dict(width=3, color="#00e676")
    ))

    # predicted
    fig.add_trace(go.Scatter(
        x=future_x,
        y=future_y,
        mode="lines",
        name="Prediction",
        line=dict(width=3, dash="dash", color="#ff9800")
    ))

    fig.update_layout(title="SOH Prediction")

    return _base(fig)


# SOH trend (improved)
def make_soh_trend_chart(df):
    if df.empty:
        return go.Figure()

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df["timestamp"],
        y=df["soh_pct"],
        mode="lines",
        line=dict(width=3, shape="spline", color="#00e676"),
        fill="tozeroy"
    ))

    fig.update_layout(title="SOH Over Time")

    return _base(fig)


def make_capacity_chart(df):
    if df.empty:
        return go.Figure()

    fig = go.Figure(go.Scatter(
        x=df["cycle_count"],
        y=df["capacity_mah"],
        mode="lines",
        line=dict(width=3, color="#58a6ff")
    ))

    fig.update_layout(title="Capacity Fade")

    return _base(fig)


def make_resistance_chart(df):
    if df.empty:
        return go.Figure()

    fig = go.Figure(go.Scatter(
        x=df["cycle_count"],
        y=df["internal_resistance_mohm"],
        mode="lines",
        line=dict(width=3, color="#ff5252")
    ))

    fig.update_layout(title="Resistance Growth")

    return _base(fig)


def make_temperature_chart(df):
    if df.empty:
        return go.Figure()

    fig = go.Figure(go.Box(
        y=df["temperature_c"],
        marker_color="#ffc107"
    ))

    fig.update_layout(title="Temperature Distribution")

    return _base(fig)


def make_fleet_gauge(fleet):
    if not fleet:
        return go.Figure()

    avg = sum(b["latest_soh"] for b in fleet) / len(fleet)

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=avg,
        number={"suffix": "%"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "#58a6ff"}
        }
    ))

    return _base(fig)


def make_battery_icon_figure(summary):
    if not summary:
        return go.Figure()

    soh = summary.get("latest_soh", 0)

    color = "#00e676" if soh > 80 else "#ff9800" if soh > 60 else "#ff5252"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=soh,
        number={"suffix": "%"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": color}
        }
    ))

    return _base(fig)