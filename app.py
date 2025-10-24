import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from streamlit_extras.metric_cards import style_metric_cards
from streamlit_extras.dataframe_explorer import dataframe_explorer

# Page configuration
st.set_page_config(
    page_title="MindScape – Global Mental Health & Well-being Analytics",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    /* Hide default Streamlit menu */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Custom styling */
    .main {
        background-color: #f8f9fa;
    }
    
    /* Card styling */
    .css-1r6slb0 {
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        padding: 20px;
        background-color: white;
        margin-bottom: 20px;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #f0f2f6;
    }
    
    /* Title styling */
    .css-10trblm {
        color: #1e88e5;
    }
</style>
""", unsafe_allow_html=True)

# Load and preprocess data
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("Mental health Depression disorder Data.csv")
        # Clean column names and handle potential whitespace
        df.columns = df.columns.str.strip()
        
        # Convert Year to integer and handle missing values
        df['Year'] = pd.to_numeric(df['Year'], errors='coerce').fillna(0).astype(int)
        
        # Get disorder columns (all except Entity, Code, and Year)
        disorder_columns = [col for col in df.columns if col not in ['Entity', 'Code', 'Year']]
        
        # Convert disorder columns to float and handle missing values
        for col in disorder_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Fill remaining NA values with column mean
        df[disorder_columns] = df[disorder_columns].fillna(df[disorder_columns].mean())
        
        return df, disorder_columns
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame(), []

df, DISORDER_COLUMNS = load_data()

# Get unique years and countries
years = sorted(df['Year'].unique())
countries = sorted(df['Entity'].unique())

# Sidebar navigation
st.sidebar.title("🧠 MindScape")
page = st.sidebar.radio(
    "Navigation",
    ["🌍 Global Overview", "📈 Disorder Trends", "🇺🇳 Country Deep Dive", "📊 Analytics", "🧠 Insights"]
)

# Helper function to style metric cards
def style_metrics():
    st.markdown("""
    <style>
    div[data-testid="metric-container"] {
        background-color: #f0f7ff;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# Page 1: Global Overview
if page == "🌍 Global Overview":
    st.title("🌍 Global Mental Health Overview")
    
    # KPI Cards with styling
    style_metrics()
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🌐 Countries Covered", f"{len(countries):,}")
    with col2:
        st.metric("📅 Years of Data", f"{df['Year'].min()} - {df['Year'].max()}")
    with col3:
        st.metric("🧠 Disorders Tracked", len(DISORDER_COLUMNS))
    
    # Choropleth Map
    st.markdown("### 🌐 Global Distribution of Mental Health Disorders")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        selected_disorder = st.selectbox(
            'Select a disorder:',
            DISORDER_COLUMNS,
            key='disorder_select'
        )
    with col2:
        selected_year = st.selectbox(
            'Select year:',
            sorted(years, reverse=True),
            key='year_select'
        )
    
    # Get data for selected year
    df_selected = df[df['Year'] == selected_year]
    
    # Create choropleth map
    fig = px.choropleth(
        df_selected,
        locations="Code",
        color=selected_disorder,
        hover_name="Entity",
        hover_data={col: ':.2f' for col in DISORDER_COLUMNS if col != selected_disorder},
        color_continuous_scale=px.colors.sequential.Blues,
        title=f"Global {selected_disorder} Prevalence ({selected_year})",
        projection='natural earth',
        height=600
    )
    
    # Update layout for better visualization
    fig.update_geos(
        showcoastlines=True, 
        coastlinecolor="Black",
        showland=True, 
        landcolor="lightgray",
        showocean=True,
        oceancolor="LightBlue"
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=50, b=0),
        coloraxis_colorbar=dict(
            title=f"{selected_disorder} %",
            thicknessmode="pixels", thickness=20,
            lenmode="pixels", len=300,
            yanchor="top", y=1,
            xanchor="left", x=0.01
        )
    )
    
    st.plotly_chart(fig, use_container_width=True, use_container_height=True)
    
    # Top 10 Countries
    st.markdown("### 🏆 Top 10 Countries")
    
    # Add a slider for number of countries to show
    num_countries = st.slider("Number of countries to show:", 5, 20, 10, 1)
    
    # Get top countries for selected disorder and year
    top_countries = df_selected.nlargest(num_countries, selected_disorder)[['Entity', selected_disorder]].sort_values(
        by=selected_disorder, 
        ascending=True
    )
    
    # Create horizontal bar chart
    fig = px.bar(
        top_countries,
        x=selected_disorder,
        y='Entity',
        orientation='h',
        title=f"Top {num_countries} Countries by {selected_disorder} Prevalence ({selected_year})",
        color=selected_disorder,
        color_continuous_scale=px.colors.sequential.Blues,
        labels={selected_disorder: f"{selected_disorder} (%)"},
        height=400 + (num_countries * 10)  # Dynamic height based on number of countries
    )
    
    # Update layout for better visualization
    fig.update_layout(
        yaxis=dict(autorange="reversed"),
        xaxis_title=f"{selected_disorder} (%)",
        yaxis_title="Country",
        showlegend=False,
        hovermode='closest',
        margin=dict(l=0, r=0, t=50, b=0)
    )
    
    # Add value labels to bars
    fig.update_traces(
        texttemplate='%{x:.2f}%',
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>%{x:.2f}%<extra></extra>'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Time Series Analysis
    st.markdown("### 📈 Global Trend Over Time")
    
    # Get global average for selected disorder
    global_avg = df.groupby('Year')[selected_disorder].mean().reset_index()
    
    # Create time series plot
    fig = px.line(
        global_avg,
        x='Year',
        y=selected_disorder,
        title=f"Global Average {selected_disorder} Over Time",
        labels={selected_disorder: f"{selected_disorder} (%)"},
        height=400
    )
    
    # Add a vertical line for the selected year
    fig.add_vline(
        x=selected_year, 
        line_dash="dash", 
        line_color="red",
        annotation_text=f"Selected: {selected_year}",
        annotation_position="top left"
    )
    
    # Update layout
    fig.update_layout(
        hovermode='x unified',
        xaxis_title="Year",
        yaxis_title=f"{selected_disorder} (%)",
        showlegend=False,
        margin=dict(l=0, r=0, t=50, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)

# Disorder Trends Page
elif page == "📈 Disorder Trends":
    st.title("📈 Disorder Trends Over Time")
    
    st.markdown("### 🕒 Compare Disorder Trends")
    
    # Multi-select disorders
    selected_disorders = st.multiselect(
        'Select disorders to compare:',
        DISORDER_COLUMNS,
        default=DISORDER_COLUMNS[:3],
        key='disorder_multiselect'
    )
    
    if selected_disorders:
        # Get global averages over time for selected disorders
        disorder_trends = df.melt(
            id_vars=['Year'], 
            value_vars=selected_disorders,
            var_name='Disorder', 
            value_name='Prevalence'
        ).groupby(['Year', 'Disorder'])['Prevalence'].mean().reset_index()
        
        # Create line chart
        fig = px.line(
            disorder_trends,
            x='Year',
            y='Prevalence',
            color='Disorder',
            title='Global Disorder Trends Over Time',
            labels={'Prevalence': 'Prevalence (%)', 'Year': 'Year'},
            height=500,
            line_shape='spline',
            color_discrete_sequence=px.colors.qualitative.Plotly
        )
        
        # Update layout
        fig.update_layout(
            hovermode='x unified',
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            xaxis=dict(tickmode='linear', dtick=1 if len(years) < 20 else 5),
            margin=dict(l=0, r=0, t=50, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Add a heatmap for the selected disorders
        st.markdown("### 🔥 Disorder Heatmap by Year")
        
        # Pivot data for heatmap
        heatmap_data = disorder_trends.pivot(
            index='Year', 
            columns='Disorder', 
            values='Prevalence'
        )
        
        # Create heatmap
        fig = px.imshow(
            heatmap_data.T,
            labels=dict(x="Year", y="Disorder", color="Prevalence"),
            x=heatmap_data.index,
            y=heatmap_data.columns,
            aspect="auto",
            color_continuous_scale='Blues',
            title="Disorder Prevalence Heatmap by Year"
        )
        
        # Update layout
        fig.update_xaxes(side="bottom")
        fig.update_layout(
            xaxis_title="Year",
            yaxis_title="Disorder",
            coloraxis_colorbar=dict(title="Prevalence (%)"),
            height=300 + (len(selected_disorders) * 20),
            margin=dict(l=0, r=0, t=50, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Top 5 Countries Analysis
        st.markdown("### 🌍 Top 5 Countries Analysis")
        
        # Select a specific disorder for country analysis
        disorder_for_countries = st.selectbox(
            'Select disorder for country analysis:',
            selected_disorders,
            key='disorder_country_select'
        )
        
        # Get top 5 countries for the selected disorder
        top_countries = df[df['Year'] == df['Year'].max()].nlargest(5, disorder_for_countries)['Entity'].tolist()
        
        # Filter data for top countries and selected disorder
        country_data = df[
            (df['Entity'].isin(top_countries)) & 
            (df['Year'].isin(years))
        ][['Entity', 'Year', disorder_for_countries]]
        
        # Create line chart for top countries
        fig = px.line(
            country_data,
            x='Year',
            y=disorder_for_countries,
            color='Entity',
            title=f"{disorder_for_countries} Trends in Top 5 Countries",
            labels={disorder_for_countries: f"{disorder_for_countries} (%)"},
            height=500,
            line_shape='spline',
            color_discrete_sequence=px.colors.qualitative.Plotly
        )
        
        # Update layout
        fig.update_layout(
            hovermode='x unified',
            legend_title_text='Country',
            xaxis=dict(tickmode='linear', dtick=1 if len(years) < 20 else 5),
            margin=dict(l=0, r=0, t=50, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.warning("Please select at least one disorder to visualize trends.")

# Country Deep Dive Page
elif page == "🇺🇳 Country Deep Dive":
    st.title("🇺🇳 Country Deep Dive")
    
    # Country selection
    selected_country = st.selectbox(
        'Select a country:',
        countries,
        index=countries.index('World') if 'World' in countries else 0,
        key='country_select'
    )
    
    if selected_country:
        # Filter data for selected country
        country_data = df[df['Entity'] == selected_country]
        
        # KPI Cards
        st.markdown("### 📊 Country Overview")
        
        # Get latest year data
        latest_year_data = country_data[country_data['Year'] == country_data['Year'].max()].iloc[0]
        
        # Calculate some statistics
        highest_disorder = latest_year_data[DISORDER_COLUMNS].idxmax()
        highest_value = latest_year_data[highest_disorder]
        
        # Create columns for KPIs
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🌍 Country", selected_country)
        with col2:
            st.metric("📅 Latest Year", int(latest_year_data['Year']))
        with col3:
            st.metric(f"🔝 Highest Disorder", f"{highest_disorder}: {highest_value:.2f}%")
        
        # Radar Chart for Disorder Profile
        st.markdown("### 📊 Disorder Profile")
        
        # Get data for radar chart
        radar_data = latest_year_data[DISORDER_COLUMNS].reset_index()
        radar_data.columns = ['Disorder', 'Prevalence']
        
        # Create radar chart
        fig = px.line_polar(
            radar_data, 
            r='Prevalence', 
            theta='Disorder',
            line_close=True,
            title=f"{selected_country} - Disorder Profile ({int(latest_year_data['Year'])})"
        )
        
        # Update layout
        fig.update_traces(fill='toself')
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, radar_data['Prevalence'].max() * 1.2])
            ),
            showlegend=False,
            height=500,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Time Series for Selected Disorder
        st.markdown("### 📈 Disorder Trends Over Time")
        
        # Disorder selection
        selected_disorder = st.selectbox(
            'Select a disorder to view trend:',
            DISORDER_COLUMNS,
            index=DISORDER_COLUMNS.index(highest_disorder) if highest_disorder in DISORDER_COLUMNS else 0,
            key='country_disorder_select'
        )
        
        # Create time series plot
        fig = px.line(
            country_data,
            x='Year',
            y=selected_disorder,
            title=f"{selected_disorder} in {selected_country} Over Time",
            labels={selected_disorder: f"{selected_disorder} (%)"},
            height=400
        )
        
        # Add trend line
        fig.add_scatter(
            x=country_data['Year'],
            y=country_data[selected_disorder].rolling(window=3, min_periods=1).mean(),
            mode='lines',
            name='Trend',
            line=dict(color='red', dash='dash')
        )
        
        # Update layout
        fig.update_layout(
            hovermode='x unified',
            xaxis_title="Year",
            yaxis_title=f"{selected_disorder} (%)",
            margin=dict(l=0, r=0, t=50, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Comparison with Global Average
        st.markdown("### 🌐 Comparison with Global Average")
        
        # Calculate global average for selected disorder
        global_avg = df[df['Entity'] == 'World'][['Year', selected_disorder]]
        
        # Create comparison plot
        fig = go.Figure()
        
        # Add country line
        fig.add_trace(go.Scatter(
            x=country_data['Year'],
            y=country_data[selected_disorder],
            mode='lines+markers',
            name=selected_country,
            line=dict(color='#1f77b4', width=3)
        ))
        
        # Add global average line
        fig.add_trace(go.Scatter(
            x=global_avg['Year'],
            y=global_avg[selected_disorder],
            mode='lines',
            name='Global Average',
            line=dict(color='#ff7f0e', width=3, dash='dash')
        ))
        
        # Update layout
        fig.update_layout(
            title=f"{selected_disorder}: {selected_country} vs Global Average",
            xaxis_title="Year",
            yaxis_title=f"{selected_disorder} (%)",
            hovermode='x unified',
            height=400,
            margin=dict(l=0, r=0, t=50, b=0),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
        )
        
        st.plotly_chart(fig, use_container_width=True)

# Analytics Page
elif page == "📊 Analytics":
    st.title("📊 Distribution & Correlation Analytics")
    
    # Correlation Heatmap
    st.markdown("### 🔥 Disorder Correlation Heatmap")
    
    # Calculate correlation matrix
    corr_matrix = df[DISORDER_COLUMNS].corr()
    
    # Create heatmap
    fig = px.imshow(
        corr_matrix,
        text_auto=True,
        color_continuous_scale='RdBu_r',
        zmin=-1,
        zmax=1,
        aspect="auto",
        title="Correlation Between Different Disorders"
    )
    
    # Update layout
    fig.update_layout(
        xaxis_title="Disorder",
        yaxis_title="Disorder",
        coloraxis_colorbar=dict(title="Correlation"),
        height=600,
        margin=dict(l=0, r=0, t=50, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Scatter Plot for Two Disorders
    st.markdown("### 📍 Disorder Relationship Analysis")
    
    col1, col2 = st.columns(2)
    with col1:
        x_disorder = st.selectbox(
            'X-axis disorder:',
            DISORDER_COLUMNS,
            index=0,
            key='x_disorder'
        )
    with col2:
        y_disorder = st.selectbox(
            'Y-axis disorder:',
            [d for d in DISORDER_COLUMNS if d != x_disorder],
            index=1 if len(DISORDER_COLUMNS) > 1 else 0,
            key='y_disorder'
        )
    
    # Create scatter plot
    fig = px.scatter(
        df,
        x=x_disorder,
        y=y_disorder,
        color='Entity',
        hover_name='Entity',
        animation_frame='Year',
        title=f"Relationship between {x_disorder} and {y_disorder} Over Time",
        height=600,
        color_discrete_sequence=px.colors.qualitative.Plotly
    )
    
    # Add trend line
    fig.update_traces(
        marker=dict(size=10, opacity=0.7),
        selector=dict(mode='markers')
    )
    
    # Update layout
    fig.update_layout(
        xaxis_title=f"{x_disorder} (%)",
        yaxis_title=f"{y_disorder} (%)",
        showlegend=False,
        margin=dict(l=0, r=0, t=50, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Box Plots for Disorder Distributions
    st.markdown("### 📦 Disorder Distribution by Year")
    
    # Select disorders for box plots
    selected_disorders = st.multiselect(
        'Select disorders to compare:',
        DISORDER_COLUMNS,
        default=DISORDER_COLUMNS[:3],
        key='boxplot_disorders'
    )
    
    if selected_disorders:
        # Melt data for box plots
        box_data = df.melt(
            id_vars=['Year'], 
            value_vars=selected_disorders,
            var_name='Disorder', 
            value_name='Prevalence'
        )
        
        # Create box plots
        fig = px.box(
            box_data,
            x='Year',
            y='Prevalence',
            color='Disorder',
            points="all",
            title="Disorder Distribution by Year",
            height=500,
            color_discrete_sequence=px.colors.qualitative.Plotly
        )
        
        # Update layout
        fig.update_layout(
            xaxis_title="Year",
            yaxis_title="Prevalence (%)",
            boxmode='group',
            margin=dict(l=0, r=0, t=50, b=0),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
        )
        
        st.plotly_chart(fig, use_container_width=True)

# Insights Page
elif page == "🧠 Insights":
    st.title("🧠 Insights & Summary")
    
    # Get latest year data
    latest_year = df['Year'].max()
    df_latest = df[df['Year'] == latest_year]
    
    # Calculate some insights
    st.markdown("### 🔍 Key Insights")
    
    # Insight 1: Highest burdened disorder globally
    global_avg = df_latest[df_latest['Entity'] == 'World'][DISORDER_COLUMNS].mean()
    highest_burden = global_avg.idxmax()
    highest_value = global_avg.max()
    
    # Insight 2: Fastest growing disorder
    if len(years) > 1:
        oldest_year = df[df['Year'] == df['Year'].min()][DISORDER_COLUMNS].mean()
        latest_year_avg = df[df['Year'] == df['Year'].max()][DISORDER_COLUMNS].mean()
        growth_rates = ((latest_year_avg - oldest_year) / oldest_year * 100).sort_values(ascending=False)
        fastest_growing = growth_rates.idxmax()
        growth_rate = growth_rates.max()
    
    # Insight 3: Country with highest prevalence for each disorder
    highest_countries = {}
    for disorder in DISORDER_COLUMNS:
        max_row = df_latest.nlargest(1, disorder).iloc[0]
        highest_countries[disorder] = {
            'country': max_row['Entity'],
            'value': max_row[disorder]
        }
    
    # Display insights in columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 🌍 Highest Global Burden")
        st.metric(
            label=f"{highest_burden}",
            value=f"{highest_value:.2f}%"
        )
        st.markdown("*Global average prevalence*")
    
    with col2:
        if len(years) > 1:
            st.markdown("#### 📈 Fastest Growing")
            st.metric(
                label=f"{fastest_growing}",
                value=f"{growth_rate:+.1f}%"
            )
            st.markdown("*Change over time*")
    
    with col3:
        st.markdown("#### 🏆 Highest Prevalence")
        disorder_select = st.selectbox(
            'Select disorder:',
            DISORDER_COLUMNS,
            key='insight_disorder'
        )
        st.metric(
            label=f"in {highest_countries[disorder_select]['country']}",
            value=f"{highest_countries[disorder_select]['value']:.2f}%"
        )
    
    # Global Disorder Distribution
    st.markdown("### 🌐 Global Disorder Distribution")
    
    # Create pie chart
    fig = px.pie(
        names=global_avg.index,
        values=global_avg.values,
        title=f"Global Disorder Distribution ({latest_year})",
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Plotly
    )
    
    # Update layout
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='%{label}: %{percent}')
    
    fig.update_layout(
        showlegend=False,
        height=500,
        margin=dict(l=0, r=0, t=50, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Year-over-Year Change
    st.markdown("### 📅 Year-over-Year Change")
    
    # Calculate year-over-year change
    if len(years) > 1:
        # Get global averages by year
        yearly_avg = df[df['Entity'] == 'World'].groupby('Year')[DISORDER_COLUMNS].mean()
        
        # Calculate percentage change
        yoy_change = yearly_avg.pct_change().dropna() * 100
        
        # Create line chart
        fig = px.line(
            yoy_change,
            x=yoy_change.index,
            y=yoy_change.columns,
            title="Year-over-Year Percentage Change in Disorder Prevalence",
            labels={'value': 'Year-over-Year Change (%)', 'variable': 'Disorder'},
            height=500,
            color_discrete_sequence=px.colors.qualitative.Plotly
        )
        
        # Add horizontal line at 0
        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="gray",
            annotation_text="No Change",
            annotation_position="bottom right"
        )
        
        # Update layout
        fig.update_layout(
            hovermode='x unified',
            xaxis_title="Year",
            yaxis_title="Year-over-Year Change (%)",
            legend_title_text="Disorder",
            margin=dict(l=0, r=0, t=50, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Recommendations Section
    st.markdown("### 💡 Recommendations")
    
    # Create expandable sections for each recommendation
    with st.expander("1. Focus on High-Burden Disorders"):
        st.markdown("""
        - **Targeted Interventions**: Prioritize mental health programs for disorders with the highest prevalence.
        - **Resource Allocation**: Allocate more resources to regions with the highest burden of mental health disorders.
        - **Prevention Programs**: Implement early intervention programs for at-risk populations.
        """)
    
    with st.expander("2. Address Growing Trends"):
        st.markdown("""
        - **Research Funding**: Increase funding for research into the causes of rising disorder rates.
        - **Public Awareness**: Launch public awareness campaigns to reduce stigma and promote mental health.
        - **Policy Changes**: Advocate for policies that support mental health in workplaces and schools.
        """)
    
    with st.expander("3. Improve Data Collection"):
        st.markdown("""
        - **Standardized Reporting**: Encourage standardized reporting of mental health data across countries.
        - **Regular Updates**: Ensure data is collected and updated regularly to track progress.
        - **Disaggregated Data**: Collect data disaggregated by age, gender, and socioeconomic status.
        """)

# Footer
st.markdown("---")

# Create a nice footer with multiple columns
footer_col1, footer_col2, footer_col3 = st.columns([1, 2, 1])

with footer_col1:
    st.markdown("### 🧠 MindScape")
    st.markdown("*Global Mental Health Analytics*")

with footer_col2:
    st.markdown("### 📊 Data Source")
    st.markdown("Mental Health Disorder Prevalence - Our World in Data")

with footer_col3:
    st.markdown("### 👥 Team")
    st.markdown("Developed by Team MindScape")

# Add some space at the bottom
st.markdown("<br><br>", unsafe_allow_html=True)

# Add a small note about data privacy
st.markdown("""
<small>
    <i>Note: This dashboard is for informational purposes only and does not constitute medical advice. 
    Data is based on estimates and may not reflect the most current information.</i>
</small>
""", unsafe_allow_html=True)
