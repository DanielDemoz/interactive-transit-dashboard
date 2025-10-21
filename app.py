"""
Interactive Transit Analytics Dashboard
Main application file
Author: Daniel S. Demoz
"""

import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output, State
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Initialize the Dash app
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css'
    ],
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"}
    ],
    suppress_callback_exceptions=True
)

server = app.server
app.title = "TTC Analytics Dashboard"

# =============================================
# SAMPLE DATA GENERATION
# =============================================

def generate_sample_data():
    """Generate sample transit data for demonstration"""
    
    # Date range
    dates = pd.date_range(start='2023-01-01', end='2024-12-31', freq='D')
    routes = ['Line 1 (Yonge-University)', 'Line 2 (Bloor-Danforth)', 
              'Line 3 (Scarborough)', 'Line 4 (Sheppard)',
              '504 King Streetcar', '510 Spadina Streetcar']
    
    # Delay data
    delay_data = []
    for date in dates:
        for route in routes:
            # More delays in winter and during rush hour
            base_delays = np.random.poisson(5 if date.month in [1,2,12] else 3)
            delay_data.append({
                'date': date,
                'route': route,
                'delay_count': base_delays,
                'avg_delay_minutes': np.random.gamma(2, 3) if base_delays > 0 else 0,
                'on_time_percentage': max(70, min(98, 90 + np.random.normal(0, 5))),
                'trips_completed': np.random.randint(200, 400),
                'trips_cancelled': np.random.randint(0, 5)
            })
    
    delay_df = pd.DataFrame(delay_data)
    
    # Ridership data
    ridership_data = []
    for date in dates:
        for route in routes:
            # Higher ridership on weekdays
            base_ridership = 50000 if date.weekday() < 5 else 30000
            ridership_data.append({
                'date': date,
                'route': route,
                'ridership': int(base_ridership + np.random.normal(0, 5000)),
                'peak_hour_load': np.random.uniform(0.7, 0.95),
                'revenue': np.random.uniform(3000, 8000)
            })
    
    ridership_df = pd.DataFrame(ridership_data)
    
    return delay_df, ridership_df

# Load data
delay_df, ridership_df = generate_sample_data()

# =============================================
# HELPER FUNCTIONS
# =============================================

def create_kpi_card(title, value, delta=None, icon="fa-chart-line"):
    """Create a KPI card component"""
    
    delta_color = "success" if delta and delta > 0 else "danger" if delta and delta < 0 else "secondary"
    delta_icon = "fa-arrow-up" if delta and delta > 0 else "fa-arrow-down" if delta and delta < 0 else ""
    
    card = dbc.Card([
        dbc.CardBody([
            html.Div([
                html.I(className=f"fas {icon} fa-2x text-primary mb-2"),
                html.H6(title, className="text-muted mb-2"),
                html.H3(value, className="mb-0 text-dark font-weight-bold"),
                html.Small([
                    html.I(className=f"fas {delta_icon} text-{delta_color}"),
                    f" {delta:+.1f}%" if delta else ""
                ], className=f"text-{delta_color}")
            ])
        ])
    ], className="shadow-sm h-100")
    
    return card

# =============================================
# LAYOUT COMPONENTS
# =============================================

# Navigation bar
navbar = dbc.Navbar(
    dbc.Container([
        dbc.Row([
            dbc.Col([
                html.I(className="fas fa-subway fa-2x text-white me-2"),
                dbc.NavbarBrand("TTC Analytics Dashboard", className="ms-2 text-white font-weight-bold")
            ], width="auto"),
        ], align="center", className="g-0 w-100"),
    ], fluid=True),
    color="dark",
    dark=True,
    className="mb-4 shadow"
)

# Filters
filters = dbc.Card([
    dbc.CardBody([
        html.H5("Filters", className="card-title mb-3"),
        html.Label("Select Route:", className="fw-bold"),
        dcc.Dropdown(
            id='route-filter',
            options=[{'label': route, 'value': route} for route in delay_df['route'].unique()],
            value=delay_df['route'].unique().tolist(),
            multi=True,
            className="mb-3"
        ),
        html.Label("Date Range:", className="fw-bold"),
        dcc.DatePickerRange(
            id='date-range',
            start_date=delay_df['date'].max() - timedelta(days=90),
            end_date=delay_df['date'].max(),
            max_date_allowed=delay_df['date'].max(),
            min_date_allowed=delay_df['date'].min(),
            className="mb-3"
        ),
    ])
], className="shadow-sm mb-4")

# Dashboard tabs
tabs = dbc.Tabs([
    dbc.Tab(label="Performance Overview", tab_id="performance", label_style={"cursor": "pointer"}),
    dbc.Tab(label="Ridership Analytics", tab_id="ridership", label_style={"cursor": "pointer"}),
    dbc.Tab(label="Route Comparison", tab_id="comparison", label_style={"cursor": "pointer"}),
], id="dashboard-tabs", active_tab="performance", className="mb-4")

# =============================================
# MAIN LAYOUT
# =============================================

app.layout = dbc.Container([
    navbar,
    
    dbc.Row([
        # Sidebar with filters
        dbc.Col([
            filters,
            dbc.Card([
                dbc.CardBody([
                    html.H6("About", className="card-title"),
                    html.P("Interactive analytics dashboard for Toronto Transit Commission data.", 
                           className="small text-muted"),
                    html.Hr(),
                    html.P([
                        html.I(className="fas fa-user me-2"),
                        "Daniel S. Demoz"
                    ], className="small mb-1"),
                    html.P([
                        html.I(className="fas fa-envelope me-2"),
                        "brukd.consultant@gmail.com"
                    ], className="small mb-1"),
                ])
            ], className="shadow-sm")
        ], md=3),
        
        # Main content area
        dbc.Col([
            tabs,
            html.Div(id='tab-content')
        ], md=9)
    ])
], fluid=True, className="py-4")

# =============================================
# CALLBACKS
# =============================================

@app.callback(
    Output('tab-content', 'children'),
    [Input('dashboard-tabs', 'active_tab'),
     Input('route-filter', 'value'),
     Input('date-range', 'start_date'),
     Input('date-range', 'end_date')]
)
def render_tab_content(active_tab, selected_routes, start_date, end_date):
    """Render content based on selected tab and filters"""
    
    # Filter data
    filtered_delays = delay_df[
        (delay_df['route'].isin(selected_routes if selected_routes else delay_df['route'].unique())) &
        (delay_df['date'] >= start_date) &
        (delay_df['date'] <= end_date)
    ]
    
    filtered_ridership = ridership_df[
        (ridership_df['route'].isin(selected_routes if selected_routes else ridership_df['route'].unique())) &
        (ridership_df['date'] >= start_date) &
        (ridership_df['date'] <= end_date)
    ]
    
    if active_tab == "performance":
        return create_performance_layout(filtered_delays)
    elif active_tab == "ridership":
        return create_ridership_layout(filtered_ridership)
    elif active_tab == "comparison":
        return create_comparison_layout(filtered_delays, filtered_ridership)
    
    return html.Div("Select a tab")

def create_performance_layout(data):
    """Create performance dashboard layout"""
    
    # Calculate KPIs
    avg_otp = data['on_time_percentage'].mean()
    total_delays = data['delay_count'].sum()
    avg_delay_time = data[data['delay_count'] > 0]['avg_delay_minutes'].mean()
    reliability = (data['trips_completed'].sum() / 
                   (data['trips_completed'].sum() + data['trips_cancelled'].sum()) * 100)
    
    # Charts
    # 1. On-time performance trend
    daily_otp = data.groupby('date')['on_time_percentage'].mean().reset_index()
    otp_chart = px.line(
        daily_otp,
        x='date',
        y='on_time_percentage',
        title='On-Time Performance Trend',
        labels={'on_time_percentage': 'On-Time %', 'date': 'Date'}
    )
    otp_chart.update_traces(line_color='#1f77b4', line_width=2)
    otp_chart.update_layout(hovermode='x unified', template='plotly_white')
    
    # 2. Delays by route
    delays_by_route = data.groupby('route')['delay_count'].sum().sort_values(ascending=True)
    delay_chart = px.bar(
        x=delays_by_route.values,
        y=delays_by_route.index,
        orientation='h',
        title='Total Delays by Route',
        labels={'x': 'Number of Delays', 'y': 'Route'}
    )
    delay_chart.update_traces(marker_color='#ff7f0e')
    delay_chart.update_layout(template='plotly_white')
    
    # 3. Delay distribution
    delay_dist = data[data['avg_delay_minutes'] > 0]['avg_delay_minutes']
    dist_chart = px.histogram(
        delay_dist,
        nbins=30,
        title='Delay Duration Distribution',
        labels={'value': 'Delay Duration (minutes)', 'count': 'Frequency'}
    )
    dist_chart.update_traces(marker_color='#d62728')
    dist_chart.update_layout(template='plotly_white')
    
    return dbc.Container([
        # KPI Cards
        dbc.Row([
            dbc.Col([create_kpi_card("Avg On-Time Performance", f"{avg_otp:.1f}%", delta=2.3, icon="fa-clock")], md=3),
            dbc.Col([create_kpi_card("Total Delays", f"{int(total_delays):,}", delta=-5.2, icon="fa-exclamation-triangle")], md=3),
            dbc.Col([create_kpi_card("Avg Delay Duration", f"{avg_delay_time:.1f} min", delta=-1.8, icon="fa-hourglass-half")], md=3),
            dbc.Col([create_kpi_card("Service Reliability", f"{reliability:.1f}%", delta=0.5, icon="fa-check-circle")], md=3),
        ], className="mb-4"),
        
        # Charts
        dbc.Row([
            dbc.Col([dcc.Graph(figure=otp_chart)], md=12, className="mb-4"),
        ]),
        dbc.Row([
            dbc.Col([dcc.Graph(figure=delay_chart)], md=6),
            dbc.Col([dcc.Graph(figure=dist_chart)], md=6),
        ])
    ], fluid=True)

def create_ridership_layout(data):
    """Create ridership analytics layout"""
    
    # Calculate KPIs
    total_ridership = data['ridership'].sum()
    avg_daily = data.groupby('date')['ridership'].sum().mean()
    avg_peak_load = data['peak_hour_load'].mean() * 100
    total_revenue = data['revenue'].sum()
    
    # Charts
    # 1. Ridership trend
    daily_ridership = data.groupby('date')['ridership'].sum().reset_index()
    ridership_chart = px.area(
        daily_ridership,
        x='date',
        y='ridership',
        title='Daily Total Ridership',
        labels={'ridership': 'Passengers', 'date': 'Date'}
    )
    ridership_chart.update_traces(line_color='#2ca02c', fillcolor='rgba(44, 160, 44, 0.3)')
    ridership_chart.update_layout(hovermode='x unified', template='plotly_white')
    
    # 2. Ridership by route
    route_ridership = data.groupby('route')['ridership'].sum().sort_values(ascending=True)
    route_chart = px.bar(
        x=route_ridership.values,
        y=route_ridership.index,
        orientation='h',
        title='Total Ridership by Route',
        labels={'x': 'Total Passengers', 'y': 'Route'}
    )
    route_chart.update_traces(marker_color='#9467bd')
    route_chart.update_layout(template='plotly_white')
    
    # 3. Peak hour utilization
    peak_chart = px.box(
        data,
        x='route',
        y='peak_hour_load',
        title='Peak Hour Capacity Utilization by Route',
        labels={'peak_hour_load': 'Capacity Utilization', 'route': 'Route'}
    )
    peak_chart.update_traces(marker_color='#17becf')
    peak_chart.update_layout(template='plotly_white', xaxis_tickangle=-45)
    
    return dbc.Container([
        # KPI Cards
        dbc.Row([
            dbc.Col([create_kpi_card("Total Ridership", f"{int(total_ridership/1000000):.1f}M", delta=3.2, icon="fa-users")], md=3),
            dbc.Col([create_kpi_card("Avg Daily Ridership", f"{int(avg_daily):,}", delta=1.5, icon="fa-user-clock")], md=3),
            dbc.Col([create_kpi_card("Avg Peak Load", f"{avg_peak_load:.1f}%", delta=-0.8, icon="fa-chart-bar")], md=3),
            dbc.Col([create_kpi_card("Total Revenue", f"${int(total_revenue/1000)}K", delta=2.7, icon="fa-dollar-sign")], md=3),
        ], className="mb-4"),
        
        # Charts
        dbc.Row([
            dbc.Col([dcc.Graph(figure=ridership_chart)], md=12, className="mb-4"),
        ]),
        dbc.Row([
            dbc.Col([dcc.Graph(figure=route_chart)], md=6),
            dbc.Col([dcc.Graph(figure=peak_chart)], md=6),
        ])
    ], fluid=True)

def create_comparison_layout(delay_data, ridership_data):
    """Create route comparison layout"""
    
    # Merge data
    route_metrics = delay_data.groupby('route').agg({
        'on_time_percentage': 'mean',
        'delay_count': 'sum',
        'avg_delay_minutes': 'mean'
    }).reset_index()
    
    route_ridership = ridership_data.groupby('route')['ridership'].sum().reset_index()
    
    comparison_df = route_metrics.merge(route_ridership, on='route')
    
    # Scatter plot: OTP vs Ridership
    scatter_chart = px.scatter(
        comparison_df,
        x='ridership',
        y='on_time_percentage',
        size='delay_count',
        color='route',
        title='On-Time Performance vs Ridership by Route',
        labels={
            'ridership': 'Total Ridership',
            'on_time_percentage': 'On-Time Performance (%)',
            'delay_count': 'Total Delays'
        },
        hover_data=['avg_delay_minutes']
    )
    scatter_chart.update_layout(template='plotly_white', showlegend=True)
    
    # Radar chart for route comparison
    categories = ['On-Time %', 'Ridership', 'Reliability']
    
    fig_radar = go.Figure()
    
    for route in comparison_df['route'].head(4):  # Top 4 routes
        route_data = comparison_df[comparison_df['route'] == route].iloc[0]
        fig_radar.add_trace(go.Scatterpolar(
            r=[
                route_data['on_time_percentage'],
                route_data['ridership'] / comparison_df['ridership'].max() * 100,
                (1 - route_data['delay_count'] / comparison_df['delay_count'].max()) * 100
            ],
            theta=categories,
            fill='toself',
            name=route
        ))
    
    fig_radar.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        title='Multi-Metric Route Comparison (Normalized)',
        template='plotly_white'
    )
    
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H4("Route Comparison Analysis", className="mb-3"),
                html.P("Compare multiple routes across different performance metrics.", className="text-muted")
            ])
        ], className="mb-4"),
        
        dbc.Row([
            dbc.Col([dcc.Graph(figure=scatter_chart)], md=12, className="mb-4"),
        ]),
        dbc.Row([
            dbc.Col([dcc.Graph(figure=fig_radar)], md=12),
        ])
    ], fluid=True)

# =============================================
# RUN APPLICATION
# =============================================

if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)

