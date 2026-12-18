import logging
import base64
import math

from pathlib import Path

import pandas as pd
import plotly.express as px
import dash_leaflet as dl

from dash import Dash, html, dcc, dash_table
from dash import Input, Output, State, ctx, no_update

from database import AnimalShelter
from rescue_service import RescueService, RESCUE_CRITERIA
from ranking_service import RankingService
from analytics_service import AnalyticsService


# Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# Initialize database and business logic layers
shelter = AnimalShelter()
rescue_service = RescueService(shelter)
ranking_service = RankingService()
analytics_service = AnalyticsService(shelter)

# Initialize Dash application
app = Dash(__name__)
app.title = "Grazioso Salvare Rescue Dashboard"


# Convert database records into dashboard-compatible data
def prepare_records(animal_records):
    """Prepare MongoDB records for display in Dash."""

    dataframe = pd.DataFrame.from_records(animal_records)

    dataframe.drop(
        columns=["_id"],
        errors="ignore",
        inplace=True
    )

    dataframe.columns = dataframe.columns.astype(str)

    dataframe = dataframe.astype(object).where(
        pd.notna(dataframe),
        None
    )

    return dataframe


# Retrieve initial animal records
records = rescue_service.search_candidates(
    category="Reset"
)

df = prepare_records(records)


# Locate the original dashboard logo
logo_path = (
    Path(__file__).resolve().parent.parent
    / "GraziosoSalvareLogo.png"
)

if logo_path.is_file():
    encoded_image = base64.b64encode(
        logo_path.read_bytes()
    ).decode()

    logo = html.Img(
        src=f"data:image/png;base64,{encoded_image}",
        style={"height": "100px"}
    )
else:
    logo = html.Div("Grazioso Salvare")
    logging.warning("Dashboard logo was not found.")


# Dashboard layout
app.layout = html.Div(
    className="dashboard-shell",
    children=[

        # Dashboard hero header
        html.Div(
            className="dashboard-hero",
            children=[
                html.Div(
                    className="hero-content",
                    children=[
                        html.P(
                            "RESCUE OPERATIONS / CS-499",
                            className="hero-eyebrow"
                        ),
                        html.H1(
                            "Grazioso Salvare"
                        ),
                        html.H2(
                            "Rescue Dashboard"
                        ),
                        html.P(
                            "Rescue Candidate Management System",
                            className="hero-subtitle"
                        ),
                        html.P(
                            "Developed by Annie Carolina Rosario Pena",
                            className="hero-author"
                        )
                    ]
                ),

                html.Div(
                    logo,
                    className="hero-logo"
                )
            ],
            style={
                "display": "flex",
                "justifyContent": "space-between",
                "alignItems": "center",
                "flexWrap": "wrap",
                "padding": "45px",
                "borderRadius": "20px",
                "marginBottom": "30px",
                "background": (
                    "linear-gradient(135deg, "
                    "#24143F 0%, "
                    "#78346E 55%, "
                    "#D97878 100%)"
                ),
                "border": "1px solid #FF70B4"
            }
        ),

        # Rescue category selection
        html.Div(
            className="dashboard-panel",
            children=[
                html.H3("01 / Rescue Category"),

                html.P(
                    "Select a rescue operation to identify "
                    "potential animal candidates."
                ),

                dcc.RadioItems(
                    id="filter-type",
                    options=[
                        {
                            "label": html.Span(
                                [
                                    html.Img(
                                        src=app.get_asset_url("water-rescue.svg"),
                                        className="rescue-icon",
                                        alt=""
                                    ),
                                    html.Span("Water Rescue")
                                ],
                                className="rescue-option-content"
                            ),
                            "value": "Water"
                        },
                        {
                            "label": html.Span(
                                [
                                    html.Img(
                                        src=app.get_asset_url("mountain-rescue.svg"),
                                        className="rescue-icon",
                                        alt=""
                                    ),
                                    html.Span("Mountain or Wilderness Rescue")
                                ],
                                className="rescue-option-content"
                            ),
                            "value": "Mountain"
                        },
                        {
                            "label": html.Span(
                                [
                                    html.Img(
                                        src=app.get_asset_url("disaster-rescue.svg"),
                                        className="rescue-icon",
                                        alt=""
                                    ),
                                    html.Span("Disaster or Individual Tracking")
                                ],
                                className="rescue-option-content"
                            ),
                            "value": "Disaster"
                        },
                        {
                            "label": html.Span(
                                [
                                    html.Img(
                                        src=app.get_asset_url("all-animals.svg"),
                                        className="rescue-icon",
                                        alt=""
                                    ),
                                    html.Span("All Animals")
                                ],
                                className="rescue-option-content"
                            ),
                            "value": "Reset"
                        }
                    ],
                    value="Reset",
                    className="rescue-options",
                    labelStyle={
                        "display": "flex",
                        "alignItems": "center",
                        "gap": "10px",
                        "padding": "20px",
                        "backgroundColor": "#27223D",
                        "color": "#E8E1F2",
                        "border": "1px solid #654264",
                        "borderRadius": "12px",
                        "cursor": "pointer",
                        "flex": "1"
                    },
                    style={
                        "display": "flex",
                        "gap": "15px",
                        "flexWrap": "wrap"
                    }
                )
            ],
            style={
                "backgroundColor": "#1C1930",
                "padding": "25px",
                "borderRadius": "16px",
                "border": "1px solid #493557",
                "marginBottom": "25px"
            }
        ),

        # Custom candidate search
        html.Div(
            className="dashboard-panel",
            children=[
                html.H3("02 / Custom Candidate Search"),

                html.P(
                    "Refine your search using breed "
                    "and age requirements."
                ),

                html.Div(
                    className="search-controls",
                    children=[
                        html.Div(
                            children=[
                                html.Label(
                                    "Animal Breed",
                                    htmlFor="breed-input"
                                ),

                                dcc.Input(
                                    id="breed-input",
                                    type="text",
                                    placeholder="Enter animal breed",
                                    debounce=True,
                                    style={
                                        "width": "100%"
                                    }
                                )
                            ],
                            style={
                                "flex": "2",
                                "minWidth": "200px"
                            }
                        ),

                        html.Div(
                            children=[
                                html.Label(
                                    "Minimum Age (Weeks)",
                                    htmlFor="min-age-input"
                                ),

                                dcc.Input(
                                    id="min-age-input",
                                    type="number",
                                    min=0,
                                    placeholder="Minimum age",
                                    style={
                                        "width": "100%"
                                    }
                                )
                            ],
                            style={
                                "flex": "1",
                                "minWidth": "160px"
                            }
                        ),

                        html.Div(
                            children=[
                                html.Label(
                                    "Maximum Age (Weeks)",
                                    htmlFor="max-age-input"
                                ),

                                dcc.Input(
                                    id="max-age-input",
                                    type="number",
                                    min=0,
                                    placeholder="Maximum age",
                                    style={
                                        "width": "100%"
                                    }
                                )
                            ],
                            style={
                                "flex": "1",
                                "minWidth": "160px"
                            }
                        )
                    ],
                    style={
                        "display": "flex",
                        "gap": "20px",
                        "flexWrap": "wrap",
                        "marginBottom": "20px"
                    }
                ),

                html.Div(
                    children=[
                        html.Button(
                            "Search Candidates",
                            id="search-button",
                            n_clicks=0
                        ),

                        html.Button(
                            "Reset Filters",
                            id="reset-button",
                            n_clicks=0
                        )
                    ],
                    style={
                        "display": "flex",
                        "gap": "12px",
                        "flexWrap": "wrap"
                    }
                ),

                html.Div(
                    id="search-status",
                    role="status",
                    className="search-status",
                    style={
                        "marginTop": "20px",
                        "fontWeight": "bold"
                    }
                )
            ],
            style={
                "backgroundColor": "#1C1930",
                "padding": "25px",
                "borderRadius": "16px",
                "border": "1px solid #493557",
                "marginBottom": "25px"
            }
        ),

        # Candidate ranking and prioritization
        html.Div(
            [
                html.H2(
                    "Candidate Ranking & Prioritization",
                    style={"color": "#61E5E2"}
                ),

                html.P(
                    "Rank eligible rescue candidates based on "
                    "your preferred breed and age."
                ),

                dcc.Checklist(
                    id="ranking-enabled",
                    options=[
                        {
                            "label": " Enable candidate ranking",
                            "value": "enabled"
                        }
                    ],
                    value=[],
                    style={
                        "color": "#FFB4D7",
                        "marginBottom": "20px"
                    }
                ),

                html.Label(
                    "Preferred Breed",
                    style={"color": "#FFB4D7"}
                ),

                dcc.Dropdown(
                    id="preferred-breed",
                    options=[],
                    value=None,
                    placeholder="Select a rescue category first",
                    disabled=True,
                    style={
                        "color": "#1C1930",
                        "marginBottom": "20px"
                    }
                ),

                html.Label(
                    "Preferred Age (Weeks)",
                    style={"color": "#FFB4D7"}
                ),

                dcc.Input(
                    id="preferred-age",
                    type="number",
                    min=0,
                    value=None,
                    step=1,
                    disabled=True,
                    style={
                        "width": "100%",
                        "marginBottom": "20px"
                    }
                ),

                html.Label(
                    "Breed Preference Weight (%)",
                    style={"color": "#FFB4D7"}
                ),

                dcc.Slider(
                    id="breed-weight",
                    min=0,
                    max=100,
                    step=5,
                    value=60,
                    marks={
                        0: "0%",
                        25: "25%",
                        50: "50%",
                        75: "75%",
                        100: "100%"
                    },
                    tooltip={
                        "placement": "bottom",
                        "always_visible": True
                    },
                    disabled=True
                ),

                html.Div(
                    id="ranking-weight-summary",
                    children="Breed: 60% | Age: 40%",
                    style={
                        "color": "#61E5E2",
                        "marginTop": "20px",
                        "fontWeight": "bold"
                    }
                ),

                html.P(
                    "Select a rescue category, configure your "
                    "preferences, and click Search to rank candidates.",
                    style={"marginTop": "15px"}
                ),

                html.P(
                    "Ranking scores represent preference alignment, "
                    "not certified rescue suitability.",
                    style={
                        "fontSize": "12px",
                        "color": "#FFB4D7"
                    }
                )
            ],
            style={
                "backgroundColor": "#1C1930",
                "padding": "25px",
                "borderRadius": "16px",
                "border": "1px solid #493557",
                "marginBottom": "25px"
            }
        ),

        # Interactive animal records table
        html.Div(
            className="dashboard-panel",
            children=[
                html.H3("03 / Animal Records"),

                html.P(
                    "Explore, filter, sort, and select "
                    "animal records for comparison."
                ),

                dash_table.DataTable(
                    id="datatable-id",

                    columns=[
                                {"name": "Rank", "id": "rank", "type": "numeric"},
                                {
                                    "name": "Preference Score",
                                    "id": "total_score",
                                    "type": "numeric",
                                    "format": {"specifier": ".2f"}
                                },
                                {
                                    "name": "Breed Score",
                                    "id": "breed_score",
                                    "type": "numeric",
                                    "format": {"specifier": ".2f"}
                                },
                                {
                                    "name": "Age Score",
                                    "id": "age_score",
                                    "type": "numeric",
                                    "format": {"specifier": ".2f"}
                                },
                                {
                                    "name": "Score Explanation",
                                    "id": "score_explanation"
                                }
                            ] + [
                                {
                                    "name": {
                                        "animal_id": "Animal ID",
                                        "animal_type": "Animal Type",
                                        "location_lat": "Latitude",
                                        "location_long": "Longitude",
                                        "age_upon_outcome_in_weeks": "Age (Weeks)"
                                    }.get(column, str(column).replace("_", " ").title()),
                                    "id": str(column),
                                    **(
                                        {
                                            "type": "numeric",
                                            "format": {"specifier": ".1f"}
                                        }
                                        if column == "age_upon_outcome_in_weeks"
                                        else {
                                            "type": "numeric",
                                            "format": {"specifier": ".6f"}
                                        }
                                        if column in ["location_lat", "location_long"]
                                        else {}
                                    )
                                }
                                for column in df.columns
                            ],

                    data=df.to_dict("records"),

                    editable=False,
                    filter_action="native",
                    sort_action="native",
                    sort_mode="multi",
                    row_selectable="multi",
                    row_deletable=False,
                    selected_rows=[],

                    page_action="native",
                    page_current=0,
                    page_size=10,

                    style_table={
                        "overflowX": "auto",
                        "borderRadius": "10px"
                    },

                    style_cell={
                        "backgroundColor": "#1C1930",
                        "color": "#E8E1F2",
                        "border": "1px solid #382D4D",
                        "textAlign": "left",
                        "padding": "12px",
                        "fontFamily": "Segoe UI, Arial",
                        "fontSize": "13px",
                        "minWidth": "110px",
                        "maxWidth": "250px",
                        "whiteSpace": "normal"
                    },

                    style_header={
                        "backgroundColor": "#382063",
                        "color": "#FFB4D7",
                        "fontWeight": "bold",
                        "border": "1px solid #654264",
                        "padding": "14px"
                    },

                    style_filter={
                        "backgroundColor": "#27223D",
                        "color": "#E8E1F2",
                        "border": "1px solid #493557"
                    },

                    style_data_conditional=[
                        {
                            "if": {
                                "row_index": "odd"
                            },
                            "backgroundColor": "#27223D"
                        },
                        {
                            "if": {
                                "state": "selected"
                            },
                            "backgroundColor": "#49305D",
                            "border": "1px solid #FF70B4",
                            "color": "#FFFFFF"
                        },
                        {
                            "if": {
                                "state": "active"
                            },
                            "backgroundColor": "#382063",
                            "border": "1px solid #61E5E2"
                        }
                    ]
                )
            ],
            style={
                "backgroundColor": "#1C1930",
                "padding": "25px",
                "borderRadius": "16px",
                "border": "1px solid #493557",
                "marginBottom": "25px"
            }
        ),

        # Candidate comparison
        html.Div(
            className="dashboard-panel",
            children=[
                html.H3("04 / Candidate Comparison"),

                html.P(
                    "Select two animal records to compare "
                    "their characteristics."
                ),

                html.Div(
                    id="comparison-container",
                    className="comparison-container"
                )
            ],
            style={
                "backgroundColor": "#1C1930",
                "padding": "25px",
                "borderRadius": "16px",
                "border": "1px solid #493557",
                "marginBottom": "25px"
            }
        ),

        # Rescue candidate analytics
        html.Div(
            className="dashboard-panel",
            children=[
                html.H3("05 / Rescue Candidate Analytics"),

                html.P(
                    "Visualize breed distribution and "
                    "animal geolocation information."
                ),

                html.Div(
                    className="analytics-grid",
                    children=[
                        html.Div(
                            id="graph-id",
                            className="analytics-card",
                            style={
                                "flex": "1",
                                "minWidth": "300px",
                                "backgroundColor": "#27223D",
                                "padding": "15px",
                                "borderRadius": "12px",
                                "border": "1px solid #493557"
                            }
                        ),

                        html.Div(
                            id="map-id",
                            className="analytics-card",
                            style={
                                "flex": "1",
                                "minWidth": "300px",
                                "backgroundColor": "#27223D",
                                "padding": "15px",
                                "borderRadius": "12px",
                                "border": "1px solid #493557"
                            }
                        )
                    ],
                    style={
                        "display": "flex",
                        "gap": "20px",
                        "flexWrap": "wrap"
                    }
                )
            ],
            style={
                "backgroundColor": "#1C1930",
                "padding": "25px",
                "borderRadius": "16px",
                "border": "1px solid #493557",
                "marginBottom": "25px"
            }
        ),
        # Database intelligence and aggregation analytics
html.Div(
            className="dashboard-panel",
            children=[
                html.H3(
                    "06 / Database Intelligence",
                    style={"color": "#61E5E2"}
                ),

                html.P(
                    "Explore database-driven insights generated "
                    "directly through MongoDB aggregation pipelines."
                ),

                html.Div(
                    "MONGODB AGGREGATION ENGINE",
                    style={
                        "color": "#FFB4D7",
                        "fontSize": "12px",
                        "fontWeight": "bold",
                        "letterSpacing": "2px",
                        "marginBottom": "20px"
                    }
                ),

                # Database analytics summary
                html.Div(
                    id="database-summary",
                    style={
                        "display": "grid",
                        "gridTemplateColumns": (
                            "repeat(auto-fit, minmax(180px, 1fr))"
                        ),
                        "gap": "15px",
                        "marginBottom": "25px"
                    }
                ),

                # Database aggregation charts
                html.Div(
                    children=[
                        html.Div(
                            id="database-animal-types",
                            className="analytics-card",
                            style={
                                "flex": "1",
                                "minWidth": "300px",
                                "backgroundColor": "#27223D",
                                "padding": "15px",
                                "borderRadius": "12px",
                                "border": "1px solid #493557"
                            }
                        ),

                        html.Div(
                            id="database-outcomes",
                            className="analytics-card",
                            style={
                                "flex": "1",
                                "minWidth": "300px",
                                "backgroundColor": "#27223D",
                                "padding": "15px",
                                "borderRadius": "12px",
                                "border": "1px solid #493557"
                            }
                        )
                    ],
                    style={
                        "display": "flex",
                        "gap": "20px",
                        "flexWrap": "wrap",
                        "marginBottom": "25px"
                    }
                ),

                # Rescue category statistics
                html.Div(
                    id="database-rescue-summary",
                    style={
                        "backgroundColor": "#27223D",
                        "padding": "20px",
                        "borderRadius": "12px",
                        "border": "1px solid #493557",
                        "marginBottom": "20px"
                    }
                ),

                # Database analytics status
                html.Div(
                    id="database-analytics-status",
                    role="status",
                    style={
                        "color": "#61E5E2",
                        "fontSize": "12px",
                        "marginTop": "15px"
                    }
                ),

                html.P(
                    "Database intelligence is generated using "
                    "server-side MongoDB aggregation operations.",
                    style={
                        "fontSize": "12px",
                        "color": "#B9A8D1",
                        "marginTop": "15px"
                    }
                )
            ],
            style={
                "backgroundColor": "#1C1930",
                "padding": "25px",
                "borderRadius": "16px",
                "border": "1px solid #493557",
                "marginBottom": "25px"
            }
        ),

        # Dashboard footer
        html.Div(
            className="dashboard-footer",
            children=[
                html.H4(
                    "GRAZIOSO SALVARE"
                ),

                html.P(
                    "Rescue Candidate Management System"
                ),

                html.P(
                    "CS-499 Computer Science Capstone"
                ),

                html.P(
                    "Designed and developed by "
                    "Annie Carolina Rosario Pena"
                )
            ],
            style={
                "textAlign": "center",
                "padding": "25px",
                "borderTop": "1px solid #493557",
                "fontSize": "12px"
            }
        )
    ],

    style={
        "padding": "30px",
        "maxWidth": "1800px",
        "margin": "0 auto",
        "fontFamily": "Segoe UI, Arial, sans-serif"
    }
)

# Configure ranking preferences by rescue category
@app.callback(
    Output("preferred-breed", "options"),
    Output("preferred-breed", "value"),
    Output("preferred-breed", "disabled"),
    Output("preferred-age", "min"),
    Output("preferred-age", "max"),
    Output("preferred-age", "value"),
    Output("preferred-age", "disabled"),
    Output("breed-weight", "disabled"),
    Output("breed-weight", "value"),
    Output("ranking-enabled", "value"),
    Input("filter-type", "value")
)
def configure_ranking_preferences(category):
    """Configure ranking controls for the selected category."""

    if category not in RESCUE_CRITERIA:
        return [], None, True, 0, None, None, True, True, 60, []

    criteria = RESCUE_CRITERIA[category]

    breed_options = [
        {"label": breed, "value": breed}
        for breed in criteria["breeds"]
    ]

    minimum_age = criteria["min_age"]
    maximum_age = criteria["max_age"]

    preferred_age = (minimum_age + maximum_age) // 2

    return (
        breed_options,
        criteria["breeds"][0],
        False,
        minimum_age,
        maximum_age,
        preferred_age,
        False,
        False,
        60,
        []
    )


# Display the current preference weight distribution
@app.callback(
    Output("ranking-weight-summary", "children"),
    Input("breed-weight", "value")
)
def update_weight_summary(breed_weight):
    """Display the complementary breed and age weights."""

    if breed_weight is None:
        breed_weight = 60

    age_weight = 100 - breed_weight

    return f"Breed: {breed_weight}% | Age: {age_weight}%"


# Search and reset callback
@app.callback(
    Output("datatable-id", "data"),
    Output("datatable-id", "selected_rows"),
    Output("datatable-id", "page_current"),
    Output("search-status", "children"),
    Output("filter-type", "value"),
    Output("breed-input", "value"),
    Output("min-age-input", "value"),
    Output("max-age-input", "value"),

    Input("search-button", "n_clicks"),
    Input("filter-type", "value"),
    Input("reset-button", "n_clicks"),

    State("breed-input", "value"),
    State("min-age-input", "value"),
    State("max-age-input", "value"),
    State("ranking-enabled", "value"),
    State("preferred-breed", "value"),
    State("preferred-age", "value"),
    State("breed-weight", "value")
)
def update_dashboard(
    _search_clicks,
    category,
    _reset_clicks,
    breed,
    min_age,
    max_age,
    ranking_enabled,
    preferred_breed,
    preferred_age,
    breed_weight
):
    """Retrieve records using the selected search criteria."""

    triggered_control = ctx.triggered_id

    resetting = triggered_control == "reset-button"

    if resetting:
        category = "Reset"
        breed = None
        min_age = None
        max_age = None

    if category is None:
        category = "Reset"

    if isinstance(breed, str):
        breed = breed.strip() or None

    try:
        # Retrieve matching records through the service layer
        matching_records = rescue_service.search_candidates(
            category=category,
            breed=breed,
            min_age=min_age,
            max_age=max_age
        )

        # Apply candidate ranking when enabled
        if (
                triggered_control == "search-button"
                and ranking_enabled
                and category in RESCUE_CRITERIA
        ):
            matching_records = ranking_service.rank_candidates(
                matching_records,
                category,
                preferred_breed,
                preferred_age,
                breed_weight
            )

        # Prepare records for display
        filtered_df = prepare_records(matching_records)

        table_data = filtered_df.to_dict("records")

        record_count = len(table_data)

        if record_count == 0:
            status = html.Span(
                "No animals match the selected criteria.",
                style={"color": "#946200"}
            )
        else:
            status = html.Span(
                f"Matching animal records: {record_count:,}",
                style={"color": "#237A45"}
            )

        logging.info(
            "Dashboard search returned %s records.",
            record_count
        )

        # Reset controls only when requested
        control_values = (
            ("Reset", None, None, None)
            if resetting
            else (no_update,) * 4
        )

        return (
            table_data,
            [],
            0,
            status,
            *control_values
        )

    except ValueError as error:
        logging.warning(
            "Invalid search criteria: %s",
            error
        )

        return (
            no_update,
            no_update,
            no_update,
            html.Span(
                str(error),
                style={"color": "#B22222"}
            ),
            no_update,
            no_update,
            no_update,
            no_update
        )

    except Exception:
        logging.exception(
            "Unable to retrieve dashboard records."
        )

        return (
            no_update,
            no_update,
            no_update,
            html.Span(
                "Unable to retrieve animal records. "
                "Please try again.",
                style={"color": "#B22222"}
            ),
            no_update,
            no_update,
            no_update,
            no_update
        )


# Helper function for missing display values
def display_value(value):
    """Return a readable value for dashboard components."""

    if value is None:
        return "Not available"

    if isinstance(value, float) and not math.isfinite(value):
        return "Not available"

    if isinstance(value, str):
        if value.strip().lower() in ("", "none", "nan"):
            return "Not available"

    return str(value)


# Helper function for selected table records
def get_selected_records(view_data, selected_rows):
    """Retrieve selected records using valid row indices."""

    if not view_data or not selected_rows:
        return []

    return [
        view_data[index]
        for index in selected_rows
        if isinstance(index, int)
        and 0 <= index < len(view_data)
    ]


# Helper function for candidate comparison cards
def create_candidate_card(record, candidate_number):
    """Create a visual summary of an animal candidate."""
    accent_color = (
        "#FF70B4" if candidate_number == 1
        else "#61E5E2"
    )
    fields = [
        ("Animal ID", "animal_id"),
        ("Name", "name"),
        ("Animal Type", "animal_type"),
        ("Breed", "breed"),
        ("Age in Weeks", "age_upon_outcome_in_weeks"),
        ("Sex Upon Outcome", "sex_upon_outcome"),
        ("Outcome Type", "outcome_type")
    ]

    details = []

    for label, field in fields:
        value = record.get(field)

        if field == "age_upon_outcome_in_weeks":
            try:
                value = f"{float(value):.1f}"
            except (TypeError, ValueError):
                pass

        details.append(
            html.P([
                html.Strong(f"{label}: "),
                display_value(value)
            ])
        )

    return html.Div(
        children=[
            html.H4(
                f"CANDIDATE {candidate_number:02d}",
                style={
                    "color": accent_color,
                    "fontSize": "16px",
                    "fontWeight": "800",
                    "letterSpacing": "2px"
                }
            ),
            html.Hr(),
            *details
        ],
        style={
            "border": f"1px solid {accent_color}",
            "boxShadow": f"0 0 15px {accent_color}20",
            "borderRadius": "16px",
            "padding": "25px",
            "backgroundColor": "#27223D",
            "color": "#E8E1F2",
            "flex": "1",
            "minWidth": "250px"
        }
    )


# Candidate comparison callback
@app.callback(
    Output("comparison-container", "children"),

    Input("datatable-id", "derived_virtual_data"),
    Input(
        "datatable-id",
        "derived_virtual_selected_rows"
    ),

    State("datatable-id", "data")
)
def update_comparison(
    view_data,
    selected_rows,
    table_data
):
    """Retrieve and display two selected animal candidates."""

    if view_data is None:
        view_data = table_data or []

    selected_records = get_selected_records(
        view_data,
        selected_rows
    )

    if not selected_records:
        return html.P(
            "Select two animals from the table "
            "to begin a comparison."
        )

    if len(selected_records) != 2:
        return html.P(
            "Please select exactly two animal records.",
            style={"color": "#946200"}
        )

    try:
        animal_ids = [
            record.get("animal_id")
            for record in selected_records
        ]

        if any(
            not isinstance(animal_id, str)
            or not animal_id.strip()
            for animal_id in animal_ids
        ):
            return html.P(
                "One or more selected records "
                "have an invalid animal ID.",
                style={"color": "#B22222"}
            )

        # Retrieve selected candidates through the service layer
        comparison_records = rescue_service.compare_candidates(
            animal_ids
        )

        available_ids = {
            record.get("animal_id")
            for record in comparison_records
        }

        if any(
            animal_id not in available_ids
            for animal_id in animal_ids
        ):
            return html.P(
                "One or more selected candidates "
                "could not be retrieved."
            )

        # Preserve the exact selected outcome records.
        # An animal ID may appear in multiple shelter records.
        candidate_cards = [
            create_candidate_card(record, index)
            for index, record in enumerate(
                selected_records,
                start=1
            )
        ]

        return html.Div(
            children=candidate_cards,
            style={
                "display": "flex",
                "gap": "20px",
                "flexWrap": "wrap"
            }
        )

    except Exception:
        logging.exception(
            "Candidate comparison failed."
        )

        return html.P(
            "Unable to compare the selected candidates.",
            style={"color": "#B22222"}
        )


# Breed distribution callback
@app.callback(
    Output("graph-id", "children"),

    Input("datatable-id", "derived_virtual_data"),
    State("datatable-id", "data")
)
def update_graphs(view_data, table_data):
    """Display a dynamic breed distribution donut chart."""

    if view_data is None:
        view_data = table_data or []

    filtered_df = pd.DataFrame.from_records(view_data)

    if filtered_df.empty:
        return html.P(
            "No animals match the selected criteria."
        )

    if "breed" not in filtered_df.columns:
        return html.P(
            "Breed information is unavailable."
        )

    # Normalize missing breed information
    filtered_df["breed"] = (
        filtered_df["breed"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .replace("", "Unknown")
    )

    # Calculate breed distribution
    breed_counts = filtered_df["breed"].value_counts()

    total_records = len(filtered_df)

    # Retain the three most common breeds
    top_breeds = breed_counts.head(3)

    chart_data = top_breeds.rename_axis(
        "breed"
    ).reset_index(name="count")

    # Group remaining breeds into one category
    other_count = int(breed_counts.iloc[3:].sum())

    if other_count > 0:
        chart_data = pd.concat(
            [
                chart_data,
                pd.DataFrame({
                    "breed": ["Other Breeds"],
                    "count": [other_count]
                })
            ],
            ignore_index=True
        )

    # Retro Miami Sunset color palette
    chart_colors = [
        "#FF70B4",
        "#61E5E2",
        "#FFAD75",
        "#A461D5"
    ]

    # Create the donut chart
    figure = px.pie(
        chart_data,
        names="breed",
        values="count",
        hole=0.65,
        title="Animal Distribution by Breed",
        color_discrete_sequence=chart_colors
    )

    # Configure chart appearance and hover information
    figure.update_traces(
        sort=False,
        textinfo="none",
        marker=dict(
            line=dict(
                color="#27223D",
                width=2
            )
        ),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Records: %{value:,}<br>"
            "Percentage: %{percent:.1%}"
            "<extra></extra>"
        ),
        domain=dict(
            x=[0.0, 0.52],
            y=[0.0, 1.0]
        )
    )

    # Add the dynamic record count to the donut center
    figure.add_annotation(
        x=0.26,
        y=0.5,
        xref="paper",
        yref="paper",
        text=(
            "<span style='font-size:11px;"
            "color:#B9A8D1'>RECORDS</span><br>"
            "<span style='font-size:26px;"
            "color:#FF70B4'>"
            f"<b>{total_records:,}</b></span>"
        ),
        showarrow=False,
        xanchor="center",
        yanchor="middle",
        align="center"
    )

    # Display breed percentages in the legend
    legend_labels = [
        f"{row['breed']} "
        f"({row['count'] / total_records:.1%})"
        for _, row in chart_data.iterrows()
    ]

    figure.update_traces(
        labels=legend_labels
    )

    # Apply dark dashboard styling
    figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            family="Segoe UI, Arial, sans-serif",
            color="#E8E1F2",
            size=12
        ),

        title=dict(
            x=0.02,
            font=dict(
                size=16,
                color="#61E5E2"
            )
        ),

        legend=dict(
            orientation="v",
            x=0.56,
            y=0.5,
            xanchor="left",
            yanchor="middle",
            bgcolor="rgba(0,0,0,0)",
            font=dict(
                size=11,
                color="#E8E1F2"
            )
        ),

        hoverlabel=dict(
            bgcolor="#27223D",
            bordercolor="#FF70B4",
            font_color="#E8E1F2"
        ),

        margin=dict(
            l=10,
            r=10,
            t=55,
            b=20
        ),

        height=420,
        showlegend=True
    )

    return dcc.Graph(
        figure=figure,
        config={
            "displayModeBar": False,
            "responsive": True
        },
        style={"width": "100%"}
    )

# Coordinate validation helper
def get_valid_coordinates(record):
    """Validate animal latitude and longitude values."""

    try:
        latitude = float(record.get("location_lat"))
        longitude = float(record.get("location_long"))

        if not math.isfinite(latitude):
            return None

        if not math.isfinite(longitude):
            return None

        if not -90 <= latitude <= 90:
            return None

        if not -180 <= longitude <= 180:
            return None

        return [latitude, longitude]

    except (TypeError, ValueError, OverflowError):
        return None


# Geolocation map callback
@app.callback(
    Output("map-id", "children"),

    Input("datatable-id", "derived_virtual_data"),
    Input(
        "datatable-id",
        "derived_virtual_selected_rows"
    ),

    State("datatable-id", "data")
)
def update_map(
    view_data,
    selected_rows,
    table_data
):
    """Display valid locations for selected animal records."""

    if view_data is None:
        view_data = table_data or []

    if not view_data:
        return html.P(
            "No animal locations are available."
        )

    selected_records = get_selected_records(
        view_data,
        selected_rows
    )

    # Display the first visible record when no row is selected
    if not selected_records:
        selected_records = view_data[:1]

    markers = []
    valid_locations = []

    for record in selected_records:

        coordinates = get_valid_coordinates(record)

        if coordinates is None:
            continue

        valid_locations.append(coordinates)

        animal_name = display_value(
            record.get("name")
        )

        animal_breed = display_value(
            record.get("breed")
        )

        animal_id = display_value(
            record.get("animal_id")
        )

        markers.append(
            dl.Marker(
                position=coordinates,
                icon={
                    "iconUrl": app.get_asset_url("map-marker.svg"),
                    "iconSize": [42, 52],
                    "iconAnchor": [21, 48],
                    "popupAnchor": [0, -45],
                    "className": "retro-map-marker"
                },
                children=[
                    dl.Tooltip(animal_breed),

                    dl.Popup([
                        html.H4(animal_name),

                        html.P(
                            f"Animal ID: {animal_id}"
                        ),

                        html.P(
                            f"Breed: {animal_breed}"
                        )
                    ])
                ]
            )
        )

    # Default map center from the original dashboard
    map_center = [30.75, -97.48]

    if valid_locations:
        map_center = [
            sum(
                location[0]
                for location in valid_locations
            ) / len(valid_locations),

            sum(
                location[1]
                for location in valid_locations
            ) / len(valid_locations)
        ]

    map_components = [
        dl.TileLayer(
            className="retro-map-tiles"
        ),
        *markers
    ]

    if not markers:
        map_status = (
            "No valid coordinates are available "
            "for the selected records."
        )
    else:
        map_status = (
            f"Displaying {len(markers)} animal location(s)."
        )

    return html.Div([
        html.H4("Animal Geolocation"),

        html.P(map_status),

        dl.Map(
            center=map_center,
            zoom=10,
            style={
                "width": "100%",
                "height": "450px"
            },
            children=map_components
        )
    ])
# Database intelligence summary card helper
def create_database_card(label, value, accent_color="#61E5E2"):
    """Create a summary card for database analytics."""

    return html.Div(
        children=[
            html.P(
                label,
                style={
                    "color": "#B9A8D1",
                    "fontSize": "12px",
                    "fontWeight": "bold",
                    "letterSpacing": "1px",
                    "textTransform": "uppercase"
                }
            ),
            html.H2(
                value,
                style={
                    "color": accent_color,
                    "fontSize": "30px",
                    "margin": "10px 0"
                }
            )
        ],
        style={
            "backgroundColor": "#27223D",
            "border": f"1px solid {accent_color}",
            "borderRadius": "12px",
            "padding": "20px",
            "textAlign": "center",
            "boxShadow": f"0 0 12px {accent_color}20"
        }
    )


# Database age formatting helper
def format_database_age(value):
    """Format database age statistics safely."""

    if value is None:
        return "N/A"

    try:
        numeric_value = float(value)

        if not math.isfinite(numeric_value):
            return "N/A"

        return f"{numeric_value:,.1f}"

    except (TypeError, ValueError, OverflowError):
        return "N/A"


# Database aggregation chart helper
def create_database_chart(
    distribution,
    category_field,
    title,
    chart_type="bar"
):
    """Create a chart from MongoDB aggregation results."""

    if not distribution:
        return html.Div([
            html.H4(title),
            html.P("No matching database records.")
        ])

    chart_data = pd.DataFrame.from_records(distribution)

    chart_colors = [
        "#FF70B4",
        "#61E5E2",
        "#FFAD75",
        "#A461D5",
        "#F6D365",
        "#82AFFF"
    ]

    if chart_type == "pie":
        figure = px.pie(
            chart_data,
            names=category_field,
            values="count",
            hole=0.55,
            title=title,
            color_discrete_sequence=chart_colors
        )

        figure.update_traces(
            textinfo="percent",
            marker=dict(
                line=dict(
                    color="#27223D",
                    width=2
                )
            ),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Records: %{value:,}<br>"
                "Percentage: %{percent:.1%}"
                "<extra></extra>"
            )
        )

    else:
        figure = px.bar(
            chart_data,
            x=category_field,
            y="count",
            color=category_field,
            title=title,
            color_discrete_sequence=chart_colors
        )

        figure.update_traces(
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Records: %{y:,}"
                "<extra></extra>"
            )
        )

        figure.update_xaxes(
            title=None,
            tickangle=-30,
            gridcolor="#493557"
        )

        figure.update_yaxes(
            title="Animal Records",
            gridcolor="#493557"
        )

    figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Segoe UI, Arial, sans-serif",
            color="#E8E1F2",
            size=12
        ),
        title=dict(
            x=0.02,
            font=dict(
                size=16,
                color="#61E5E2"
            )
        ),
        legend=dict(
            font=dict(
                color="#E8E1F2",
                size=11
            )
        ),
        hoverlabel=dict(
            bgcolor="#27223D",
            bordercolor="#FF70B4",
            font_color="#E8E1F2"
        ),
        margin=dict(
            l=30,
            r=20,
            t=60,
            b=60
        ),
        height=400,
        showlegend=(chart_type == "pie")
    )

    return dcc.Graph(
        figure=figure,
        config={
            "displayModeBar": False,
            "responsive": True
        },
        style={"width": "100%"}
    )


# Rescue category statistics card helper
def create_rescue_statistics_card(statistics):
    """Display database-generated rescue category statistics."""

    category = statistics["category"]

    category_names = {
        "Water": "Water Rescue",
        "Mountain": "Mountain or Wilderness Rescue",
        "Disaster": "Disaster or Individual Tracking"
    }

    category_colors = {
        "Water": "#61E5E2",
        "Mountain": "#FFAD75",
        "Disaster": "#FF70B4"
    }

    accent_color = category_colors.get(
        category,
        "#A461D5"
    )

    matching_breeds = statistics["matching_breeds"]

    return html.Div(
        children=[
            html.H4(
                category_names.get(category, category),
                style={
                    "color": accent_color,
                    "marginBottom": "15px"
                }
            ),

            html.H2(
                f"{statistics['candidate_count']:,}",
                style={
                    "color": accent_color,
                    "fontSize": "32px",
                    "margin": "10px 0"
                }
            ),

            html.P("Matching Candidate Records"),

            html.Hr(
                style={
                    "borderColor": "#493557"
                }
            ),

            html.P([
                html.Strong("Average Age: "),
                format_database_age(
                    statistics["average_age_weeks"]
                ),
                " weeks"
            ]),

            html.P([
                html.Strong("Minimum Age: "),
                format_database_age(
                    statistics["minimum_age_weeks"]
                ),
                " weeks"
            ]),

            html.P([
                html.Strong("Maximum Age: "),
                format_database_age(
                    statistics["maximum_age_weeks"]
                ),
                " weeks"
            ]),

            html.P([
                html.Strong("Unique Breeds: "),
                str(statistics["unique_breed_count"])
            ]),

            html.P(
                "Matching Breeds",
                style={
                    "color": accent_color,
                    "fontWeight": "bold",
                    "marginTop": "20px"
                }
            ),

            html.Ul([
                html.Li(breed)
                for breed in matching_breeds
            ]) if matching_breeds else html.P(
                "No matching breeds."
            )
        ],
        style={
            "backgroundColor": "#1C1930",
            "border": f"1px solid {accent_color}",
            "borderRadius": "12px",
            "padding": "20px",
            "flex": "1",
            "minWidth": "220px",
            "color": "#E8E1F2"
        }
    )


# Database intelligence callback
@app.callback(
    Output("database-summary", "children"),
    Output("database-animal-types", "children"),
    Output("database-outcomes", "children"),
    Output("database-rescue-summary", "children"),
    Output("database-analytics-status", "children"),

    Input("datatable-id", "data")
)
def update_database_intelligence(_table_data):
    """Display collection-wide MongoDB aggregation analytics."""

    try:
        # Retrieve database-generated analytics
        summary = analytics_service.get_dashboard_summary()

        rescue_statistics = (
            analytics_service.get_all_rescue_statistics()
        )

        age_statistics = summary["age_statistics"]

        # Create database summary cards
        summary_cards = [
            create_database_card(
                "Total Animal Records",
                f"{summary['total_records']:,}",
                "#FF70B4"
            ),

            create_database_card(
                "Average Age (Weeks)",
                format_database_age(
                    age_statistics["average_age_weeks"]
                ),
                "#61E5E2"
            ),

            create_database_card(
                "Minimum Age (Weeks)",
                format_database_age(
                    age_statistics["minimum_age_weeks"]
                ),
                "#FFAD75"
            ),

            create_database_card(
                "Maximum Age (Weeks)",
                format_database_age(
                    age_statistics["maximum_age_weeks"]
                ),
                "#A461D5"
            )
        ]

        # Create animal type distribution chart
        animal_type_chart = create_database_chart(
            summary["animal_type_distribution"],
            "animal_type",
            "Animal Type Distribution",
            chart_type="pie"
        )

        # Create shelter outcome distribution chart
        outcome_chart = create_database_chart(
            summary["outcome_distribution"],
            "outcome_type",
            "Shelter Outcome Distribution",
            chart_type="bar"
        )

        # Create rescue category statistics cards
        rescue_summary = html.Div([
            html.H4(
                "Rescue Category Intelligence",
                style={
                    "color": "#61E5E2",
                    "marginBottom": "20px"
                }
            ),

            html.P(
                "Database-generated statistics for all "
                "supported rescue categories."
            ),

            html.Div(
                children=[
                    create_rescue_statistics_card(statistics)
                    for statistics in rescue_statistics
                ],
                style={
                    "display": "flex",
                    "gap": "15px",
                    "flexWrap": "wrap"
                }
            )
        ])

        status = html.Span(
            "MongoDB analytics successfully generated. "
            "Statistics represent the entire database "
            "and are independent of table filters.",
            style={
                "color": "#61E5E2",
                "fontWeight": "bold"
            }
        )

        logging.info(
            "Database intelligence successfully updated."
        )

        return (
            summary_cards,
            animal_type_chart,
            outcome_chart,
            rescue_summary,
            status
        )

    except Exception:
        logging.exception(
            "Unable to generate database intelligence."
        )

        return (
            [],
            html.P("Animal type analytics unavailable."),
            html.P("Outcome analytics unavailable."),
            html.P("Rescue category analytics unavailable."),
            html.Span(
                "Unable to retrieve database analytics. "
                "Please try again.",
                style={"color": "#FF70B4"}
            )
        )


# Run the dashboard application
if __name__ == "__main__":
    try:
        logging.info(
            "Starting Grazioso Salvare Rescue Dashboard."
        )

        app.run(
            host="127.0.0.1",
            port=8051,
            debug=False
        )

    finally:
        shelter.close()
