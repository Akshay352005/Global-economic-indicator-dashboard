import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import dash
from dash import dcc, html
from dash.dependencies import Input, Output

# --- Helper Function: Clean Numeric Columns ---
def clean_numeric_column(series):
    """
    Cleans a pandas Series that contains numbers as strings
    by removing '$', ',', '%', and spaces, then converting to numeric.
    """
    if not pd.api.types.is_numeric_dtype(series):
        series = series.astype(str).str.replace(r'[$,%]', '', regex=True)
        series = series.str.replace(r'\s', '', regex=True)
        return pd.to_numeric(series, errors='coerce')
    return series

# --- Data Loading and Cleaning Function ---
def load_and_clean_data():
    """Loads and cleans all necessary dataframes for the dashboard."""
    try:
        # Load main data
        df_world_2023 = pd.read_csv("world-data-2023.csv")
        df_gdp_worldbank = pd.read_csv("worldbank_gdp.csv", skiprows=4)
        df_median_income = pd.read_csv("median_income.csv")
        
        # Load data from c2001 and plastics
        df_gdp_ppp_total = pd.read_csv("c2001.csv")
        df_plastics = pd.read_csv("new-plastics-economy-global commitment.csv")

        # Load new set of files
        df_pop_growth = pd.read_csv("c2002.csv")
        df_gdp_growth = pd.read_csv("c2003.csv")
        df_gdp_pc_ppp = pd.read_csv("c2004.csv")
        df_mil_exp = pd.read_csv("c2034.csv")
        df_elec = pd.read_csv("c2053.csv")
        df_birth_rate = pd.read_csv("c2054.csv")

        # --- Clean df_world_2023 ---
        cols_to_clean = [
            'Density (P/Km2)', 'Agricultural Land( %)', 'Land Area(Km2)', 
            'Armed Forces size', 'Co2-Emissions', 'CPI', 'CPI Change (%)', 
            'Forested Area (%)', 'Gasoline Price', 'GDP', 
            'Gross primary education enrollment (%)', 'Gross tertiary education enrollment (%)', 
            'Minimum wage', 'Out of pocket health expenditure', 'Population', 
            'Population: Labor force participation (%)', 'Tax revenue (%)', 
            'Total tax rate', 'Unemployment rate', 'Urban_population'
        ]
        
        for col in cols_to_clean:
            if col in df_world_2023.columns:
                df_world_2023[col] = clean_numeric_column(df_world_2023[col])

        # --- Clean df_gdp_worldbank ---
        df_gdp_worldbank = df_gdp_worldbank.drop(columns=['2020', 'Unnamed: 65'], errors='ignore')
        df_gdp_melted = df_gdp_worldbank.melt(
            id_vars=['Country Name', 'Country Code', 'Indicator Name', 'Indicator Code'],
            var_name='Year',
            value_name='GDP per Capita'
        )
        df_gdp_melted['Year'] = pd.to_numeric(df_gdp_melted['Year'], errors='coerce')
        df_gdp_melted = df_gdp_melted.dropna(subset=['Year', 'GDP per Capita'])
        df_gdp_melted['Year'] = df_gdp_melted['Year'].astype(int)

        # --- Clean df_median_income ---
        df_median_income['pop2021'] = clean_numeric_column(df_median_income['pop2021'])
        
        # --- Clean df_gdp_ppp_total (c2001.csv) ---
        df_gdp_ppp_total = df_gdp_ppp_total.rename(columns={"Name": "Country", "Value": "Total GDP (PPP)"})
        df_gdp_ppp_total['Total GDP (PPP)'] = clean_numeric_column(df_gdp_ppp_total['Total GDP (PPP)'])

        # --- Clean df_plastics ---
        df_plastics = df_plastics.rename(columns={"plastic_packaging_volume_in_tons": "Plastic Volume"})
        df_plastics['Plastic Volume'] = clean_numeric_column(df_plastics['Plastic Volume'])
        
        # --- Clean new CSV files ---
        df_pop_growth = df_pop_growth.rename(columns={"Name": "Country", "Value": "Population Growth Rate"})
        df_pop_growth['Population Growth Rate'] = clean_numeric_column(df_pop_growth['Population Growth Rate'])

        df_gdp_growth = df_gdp_growth.rename(columns={"Name": "Country", "Value": "GDP Real Growth Rate"})
        df_gdp_growth['GDP Real Growth Rate'] = clean_numeric_column(df_gdp_growth['GDP Real Growth Rate'])

        df_gdp_pc_ppp = df_gdp_pc_ppp.rename(columns={"Name": "Country", "Value": "GDP per Capita (PPP)"})
        df_gdp_pc_ppp['GDP per Capita (PPP)'] = clean_numeric_column(df_gdp_pc_ppp['GDP per Capita (PPP)'])

        df_mil_exp = df_mil_exp.rename(columns={"Name": "Country", "Value": "Military Expenditure (% GDP)"})
        df_mil_exp['Military Expenditure (% GDP)'] = clean_numeric_column(df_mil_exp['Military Expenditure (% GDP)'])

        df_elec = df_elec.rename(columns={"Name": "Country", "Value": "Electricity Consumption (B kWh)"})
        df_elec['Electricity Consumption (B kWh)'] = clean_numeric_column(df_elec['Electricity Consumption (B kWh)'])

        df_birth_rate = df_birth_rate.rename(columns={"Name": "Country", "Value": "Birth Rate"})
        df_birth_rate['Birth Rate'] = clean_numeric_column(df_birth_rate['Birth Rate'])

        return (df_world_2023, df_gdp_melted, df_median_income, 
                df_gdp_ppp_total, df_plastics, df_pop_growth, df_gdp_growth, 
                df_gdp_pc_ppp, df_mil_exp, df_elec, df_birth_rate)

    except FileNotFoundError as e:
        print(f"Error: {e}. Make sure all CSV files are in the same directory.")
        return (None,) * 11
    except Exception as e:
        print(f"Error loading data: {e}")
        return (None,) * 11

# --- Plot Creation Functions (using Plotly) ---

def create_plot_1(df):
    """Plot 1: Top 20 Countries by GDP"""
    df_gdp_top20 = df[['Country', 'GDP']].dropna().sort_values('GDP', ascending=False).head(20)
    fig = px.bar(df_gdp_top20, y='Country', x='GDP', orientation='h',
                 title='Top 20 Countries by GDP (Current USD)', 
                 labels={'GDP': 'GDP (Current USD)', 'Country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig

def create_plot_2(df):
    """Plot 2: GDP vs. Life Expectancy"""
    df_gdp_life = df[['Country', 'GDP', 'Life expectancy', 'Population']].dropna()
    fig = px.scatter(df_gdp_life, x='GDP', y='Life expectancy',
                     size='Population', hover_name='Country',
                     log_x=True, size_max=60,
                     title='GDP (Log Scale) vs. Life Expectancy',
                     labels={'GDP': 'GDP (Log Scale)', 'Life expectancy': 'Life Expectancy (Years)'})
    return fig

def create_plot_3(df):
    """Plot 3: Distribution of Inflation Rates"""
    inflation_data = df['CPI Change (%)'].dropna()
    inflation_data_capped = inflation_data[inflation_data < 50]
    fig = px.histogram(inflation_data_capped, x='CPI Change (%)',
                       title='Distribution of Inflation Rates (Capped at 50%)',
                       labels={'CPI Change (%)': 'Inflation Rate (%)'})
    return fig

def create_plot_4(df):
    """Plot 4: Top 20 Countries by Population"""
    df_pop_top20 = df[['Country', 'Population']].dropna().sort_values('Population', ascending=False).head(20)
    fig = px.bar(df_pop_top20, y='Country', x='Population', orientation='h',
                 title='Top 20 Countries by Population',
                 labels={'Population': 'Population', 'Country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig

def create_plot_5(df):
    """Plot 5: Unemployment Rate vs. Inflation (Phillips Curve Idea)"""
    df_phillips = df[['Country', 'Unemployment rate', 'CPI Change (%)', 'Population']].dropna()
    df_phillips = df_phillips[(df_phillips['CPI Change (%)'] < 50) & (df_phillips['Unemployment rate'] < 40)]
    fig = px.scatter(df_phillips, x='Unemployment rate', y='CPI Change (%)',
                     size='Population', hover_name='Country',
                     size_max=60,
                     title='Unemployment Rate vs. Inflation (Capped)',
                     labels={'Unemployment rate': 'Unemployment Rate (%)', 'CPI Change (%)': 'Inflation Rate (%)'})
    return fig

def create_plot_6(df_gdp):
    """Plot 6: GDP per Capita Time Series for Select Countries"""
    countries_to_plot = ['United States', 'China', 'India', 'Germany', 'Japan', 'Nigeria', 'Brazil', 'United Kingdom']
    df_gdp_subset = df_gdp[df_gdp['Country Name'].isin(countries_to_plot)]
    fig = px.line(df_gdp_subset, x='Year', y='GDP per Capita', color='Country Name',
                  title='GDP per Capita (1960-2019) for Select Countries',
                  labels={'GDP per Capita': 'GDP per Capita (Current USD)'})
    return fig

def create_plot_7(df):
    """Plot 7: Correlation Matrix Heatmap"""
    correlation_cols = [
        'GDP', 'Life expectancy', 'Birth Rate', 'Infant mortality',
        'CPI Change (%)', 'Unemployment rate', 'Fertility Rate',
        'Gross tertiary education enrollment (%)', 'Population', 'Co2-Emissions'
    ]
    df_corr = df[correlation_cols].dropna()
    corr_matrix = df_corr.corr()
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.columns,
        colorscale='RdBu_r',
        zmid=0,
        text=corr_matrix.values,
        texttemplate="%{text:.2f}",
        textfont={"size": 8}
    ))
    fig.update_layout(title='Correlation Matrix of Key Indicators',
                      xaxis_tickangle=-45)
    return fig

def create_plot_8(df_income):
    """Plot 8: Top 20 Countries by Median Household Income"""
    df_income_top20 = df_income[['country', 'medianHouseholdIncome']].dropna().sort_values('medianHouseholdIncome', ascending=False).head(20)
    fig = px.bar(df_income_top20, y='country', x='medianHouseholdIncome', orientation='h',
                 title='Top 20 Countries by Median Household Income',
                 labels={'medianHouseholdIncome': 'Median Household Income (USD)', 'country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig

def create_plot_9(df):
    """Plot 9: CO2 Emissions vs. GDP"""
    df_co2_gdp = df[['Country', 'GDP', 'Co2-Emissions', 'Population']].dropna()
    fig = px.scatter(df_co2_gdp, x='GDP', y='Co2-Emissions',
                     size='Population', hover_name='Country',
                     log_x=True, log_y=True, size_max=60,
                     title='CO2 Emissions vs. GDP (Log-Log Scale)',
                     labels={'GDP': 'GDP (Log Scale)', 'Co2-Emissions': 'CO2 Emissions (Log Scale)'})
    return fig

def create_plot_10(df_gdp):
    """Plot 10: Distribution of GDP per Capita (2019)"""
    df_gdp_2019 = df_gdp[df_gdp['Year'] == 2019].dropna(subset=['GDP per Capita'])
    fig = px.histogram(df_gdp_2019, x='GDP per Capita',
                       title='Distribution of GDP per Capita (2019)',
                       labels={'GDP per Capita': 'GDP per Capita (Current USD)'})
    return fig

def create_plot_11(df_gdp_ppp_total):
    """Plot 11: Top 20 Countries by Total GDP (PPP)"""
    df_ppp_top20 = df_gdp_ppp_total[['Country', 'Total GDP (PPP)']].dropna().sort_values('Total GDP (PPP)', ascending=False).head(20)
    fig = px.bar(df_ppp_top20, y='Country', x='Total GDP (PPP)', orientation='h',
                 title='Top 20 Countries by Total GDP (PPP)',
                 labels={'Total GDP (PPP)': 'Total GDP (PPP) (USD)', 'Country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig
    
def create_plot_12(df_plastics):
    """Plot 12: Top 20 Companies by Plastic Packaging Volume"""
    df_plastics_top20 = df_plastics[['company', 'Plastic Volume']].dropna().sort_values('Plastic Volume', ascending=False).head(20)
    fig = px.bar(df_plastics_top20, y='company', x='Plastic Volume', orientation='h',
                 title='Top 20 Companies by Plastic Packaging Volume (in Tons)',
                 labels={'Plastic Volume': 'Plastic Packaging (tons)', 'company': 'Company'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=200, r=20, t=50, b=20))
    return fig

# --- NEW PLOT FUNCTIONS ---

def create_plot_13(df):
    """Plot 13: Top 20 Countries by Population Growth Rate"""
    df_top20 = df[['Country', 'Population Growth Rate']].dropna().sort_values('Population Growth Rate', ascending=False).head(20)
    fig = px.bar(df_top20, y='Country', x='Population Growth Rate', orientation='h',
                 title='Top 20 Countries by Population Growth Rate (%)',
                 labels={'Population Growth Rate': 'Population Growth Rate (%)', 'Country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig

def create_plot_14(df):
    """Plot 14: Top 20 Countries by GDP Real Growth Rate"""
    df_top20 = df[['Country', 'GDP Real Growth Rate']].dropna().sort_values('GDP Real Growth Rate', ascending=False).head(20)
    fig = px.bar(df_top20, y='Country', x='GDP Real Growth Rate', orientation='h',
                 title='Top 20 Countries by GDP Real Growth Rate (%)',
                 labels={'GDP Real Growth Rate': 'GDP Real Growth Rate (%)', 'Country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig

def create_plot_15(df):
    """Plot 15: Top 20 Countries by GDP per Capita (PPP)"""
    df_top20 = df[['Country', 'GDP per Capita (PPP)']].dropna().sort_values('GDP per Capita (PPP)', ascending=False).head(20)
    fig = px.bar(df_top20, y='Country', x='GDP per Capita (PPP)', orientation='h',
                 title='Top 20 Countries by GDP per Capita (PPP)',
                 labels={'GDP per Capita (PPP)': 'GDP per Capita (PPP) (USD)', 'Country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig

def create_plot_16(df):
    """Plot 16: Top 20 Countries by Military Expenditure"""
    df_top20 = df[['Country', 'Military Expenditure (% GDP)']].dropna().sort_values('Military Expenditure (% GDP)', ascending=False).head(20)
    fig = px.bar(df_top20, y='Country', x='Military Expenditure (% GDP)', orientation='h',
                 title='Top 20 Countries by Military Expenditure (% of GDP)',
                 labels={'Military Expenditure (% GDP)': 'Military Expenditure (% of GDP)', 'Country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig

def create_plot_17(df):
    """Plot 17: Top 20 Countries by Electricity Consumption"""
    df_top20 = df[['Country', 'Electricity Consumption (B kWh)']].dropna().sort_values('Electricity Consumption (B kWh)', ascending=False).head(20)
    fig = px.bar(df_top20, y='Country', x='Electricity Consumption (B kWh)', orientation='h',
                 title='Top 20 Countries by Electricity Consumption (Billion kWh)',
                 labels={'Electricity Consumption (B kWh)': 'Electricity Consumption (Billion kWh)', 'Country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig

def create_plot_18(df):
    """Plot 18: Top 20 Countries by Birth Rate"""
    df_top20 = df[['Country', 'Birth Rate']].dropna().sort_values('Birth Rate', ascending=False).head(20)
    fig = px.bar(df_top20, y='Country', x='Birth Rate', orientation='h',
                 title='Top 20 Countries by Birth Rate (per 1,000 population)',
                 labels={'Birth Rate': 'Birth Rate (per 1,000 population)', 'Country': 'Country'})
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=100, r=20, t=50, b=20))
    return fig


# --- Create the Dash App ---
app = dash.Dash(__name__)

# --- Load and Process Data ---
(df_world_2023, df_gdp_melted, df_median_income, 
 df_gdp_ppp_total, df_plastics, df_pop_growth, df_gdp_growth, 
 df_gdp_pc_ppp, df_mil_exp, df_elec, df_birth_rate) = load_and_clean_data()

# Check if all dataframes loaded successfully
if all(df is not None for df in [df_world_2023, df_gdp_melted, df_median_income, 
                                 df_gdp_ppp_total, df_plastics, df_pop_growth, df_gdp_growth, 
                                 df_gdp_pc_ppp, df_mil_exp, df_elec, df_birth_rate]):
    # --- Generate all 18 plot figures ---
    fig1 = create_plot_1(df_world_2023)
    fig2 = create_plot_2(df_world_2023)
    fig3 = create_plot_3(df_world_2023)
    fig4 = create_plot_4(df_world_2023)
    fig5 = create_plot_5(df_world_2023)
    fig6 = create_plot_6(df_gdp_melted)
    fig7 = create_plot_7(df_world_2023)
    fig8 = create_plot_8(df_median_income)
    fig9 = create_plot_9(df_world_2023)
    fig10 = create_plot_10(df_gdp_melted)
    fig11 = create_plot_11(df_gdp_ppp_total)
    fig12 = create_plot_12(df_plastics)
    # Generate new figures
    fig13 = create_plot_13(df_pop_growth)
    fig14 = create_plot_14(df_gdp_growth)
    fig15 = create_plot_15(df_gdp_pc_ppp)
    fig16 = create_plot_16(df_mil_exp)
    fig17 = create_plot_17(df_elec)
    fig18 = create_plot_18(df_birth_rate)

    # --- Define App Layout ---
    app.layout = html.Div(children=[
        html.H1(children='Global Economic Indicators Dashboard', style={'textAlign': 'center', 'fontFamily': 'Arial'}),
        
        html.Div(children='An interactive dashboard displaying key economic, social, and environmental indicators.', style={'textAlign': 'center', 'marginBottom': '20px', 'fontFamily': 'Arial'}),
        
        # Grid layout for plots
        html.Div(className='plot-row', children=[
            dcc.Graph(id='graph-1', figure=fig1),
            dcc.Graph(id='graph-2', figure=fig2),
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px', 'marginBottom': '10px'}),
        
        html.Div(className='plot-row', children=[
            dcc.Graph(id='graph-3', figure=fig3),
            dcc.Graph(id='graph-4', figure=fig4),
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px', 'marginBottom': '10px'}),
        
        html.Div(className='plot-row', children=[
            dcc.Graph(id='graph-5', figure=fig5),
            dcc.Graph(id='graph-6', figure=fig6),
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px', 'marginBottom': '10px'}),
        
        html.Div(className='plot-row', children=[
            dcc.Graph(id='graph-8', figure=fig8),
            dcc.Graph(id='graph-9', figure=fig9),
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px', 'marginBottom': '10px'}),

        html.Div(className='plot-row', children=[
            dcc.Graph(id='graph-10', figure=fig10),
            dcc.Graph(id='graph-7', figure=fig7), # Heatmap
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px', 'marginBottom': '10px'}),

        html.Div(className='plot-row', children=[
            dcc.Graph(id='graph-11', figure=fig11),
            dcc.Graph(id='graph-12', figure=fig12),
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px', 'marginBottom': '10px'}),

        # Add new rows for new graphs
        html.Div(className='plot-row', children=[
            dcc.Graph(id='graph-13', figure=fig13),
            dcc.Graph(id='graph-14', figure=fig14),
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px', 'marginBottom': '10px'}),
        
        html.Div(className='plot-row', children=[
            dcc.Graph(id='graph-15', figure=fig15),
            dcc.Graph(id='graph-16', figure=fig16),
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px', 'marginBottom': '10px'}),
        
        html.Div(className='plot-row', children=[
            dcc.Graph(id='graph-17', figure=fig17),
            dcc.Graph(id='graph-18', figure=fig18),
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px', 'marginBottom': '10px'}),

    ], style={'padding': '20px', 'backgroundColor': '#f4f4f4'})

else:
    # Show an error if data loading failed
    app.layout = html.Div(children=[
        html.H1(children='Error Loading Data', style={'textAlign': 'center', 'color': 'red'}),
        html.P(children='Could not load or process one or more CSV files. Please check the file paths and data.', style={'textAlign': 'center'})
    ])

# --- Run the app ---
if __name__ == '__main__':
    print("Dash app built. Starting server...")
    print("Visit http://1.27.0.0.1:8050/ in your web browser to see the dashboard.")
    app.run(debug=True)

