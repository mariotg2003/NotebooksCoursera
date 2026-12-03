from pathlib import Path

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html


data = pd.read_csv(Path(__file__).resolve().with_name("dataset_part_2.csv"))
sites = sorted(data["LaunchSite"].unique())
mass_min = float(data["PayloadMass"].min())
mass_max = float(data["PayloadMass"].max())

app = Dash(__name__)
app.layout = html.Div(
    [
        html.H1("Falcon 9 | landing outcomes", style={"margin": "0 0 8px"}),
        html.P("Explore 90 launches from the capstone dataset. Outcome refers to first-stage landing.",
               style={"margin": "0 0 12px"}),
        html.Label("Launch site"),
        dcc.Dropdown(
            id="site",
            options=[{"label": "All sites", "value": "ALL"}]
            + [{"label": site, "value": site} for site in sites],
            value="ALL",
            clearable=False,
        ),
        html.Div(
            [
                dcc.Graph(id="outcome-chart", style={"width": "42%", "height": "300px"}),
                dcc.Graph(id="payload-chart", style={"width": "58%", "height": "300px"}),
            ],
            style={"display": "flex", "flexWrap": "wrap"},
        ),
        html.Label("Payload mass (kg)"),
        dcc.RangeSlider(
            id="payload-range",
            min=mass_min,
            max=mass_max,
            value=[mass_min, mass_max],
            step=100,
            marks={int(mass_min): str(int(mass_min)), int(mass_max): str(int(mass_max))},
            tooltip={"placement": "bottom"},
        ),
        html.P("Counts and rates are descriptive, not causal. Dataset: 2010-2020."),
    ],
    style={"fontFamily": "Arial, sans-serif", "maxWidth": "1200px", "margin": "auto", "padding": "20px"},
)


@app.callback(Output("outcome-chart", "figure"), Input("site", "value"))
def outcome_chart(site):
    if site == "ALL":
        counts = data[data["Class"] == 1].groupby("LaunchSite").size().reset_index(name="Count")
        return px.pie(counts, names="LaunchSite", values="Count", title="Successful landings by site", hole=0.4)
    if site not in sites:
        raise ValueError(f"Unknown launch site: {site}")
    subset = data[data["LaunchSite"] == site]
    counts = subset["Class"].map({0: "Not successful", 1: "Successful"}).value_counts().reset_index()
    counts.columns = ["Outcome", "Count"]
    return px.pie(counts, names="Outcome", values="Count", title=f"Landing outcomes: {site}", hole=0.4)


@app.callback(
    Output("payload-chart", "figure"),
    Input("site", "value"),
    Input("payload-range", "value"),
)
def payload_chart(site, payload_range):
    if site != "ALL" and site not in sites:
        raise ValueError(f"Unknown launch site: {site}")
    low, high = payload_range
    subset = data[data["PayloadMass"].between(low, high)].copy()
    if site != "ALL":
        subset = subset[subset["LaunchSite"] == site]
    subset["Landing outcome"] = subset["Class"].map({0: "Not successful", 1: "Successful"})
    return px.scatter(
        subset,
        x="PayloadMass",
        y="FlightNumber",
        color="Landing outcome",
        hover_data=["LaunchSite", "Date", "Orbit"],
        labels={"PayloadMass": "Payload mass (kg)", "FlightNumber": "Flight number"},
        title="Payload and landing outcome",
        color_discrete_map={"Successful": "#008f89", "Not successful": "#e76f51"},
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8050, debug=False)
