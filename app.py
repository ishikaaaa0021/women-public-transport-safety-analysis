# Import required libraries
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Set page configuration
st.set_page_config(
    page_title="Women's Public Transport Safety Analysis",
    page_icon="🚺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #FF4B4B;
        text-align: center;
        padding: 1.5rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">🚺 Women\'s Public Transport Safety Analysis Dashboard</h1>', 
            unsafe_allow_html=True)

# Generate synthetic data for demonstration
@st.cache_data
def generate_safety_data():
    np.random.seed(42)
    
    # Time periods
    time_periods = ['Early Morning (5-8am)', 'Morning (8-11am)', 'Afternoon (11am-2pm)', 
                   'Evening (2-5pm)', 'Night (5-8pm)', 'Late Night (8-11pm)', 'Very Late (11pm-5am)']
    
    # Transport modes
    transport_modes = ['Bus', 'Metro/Subway', 'Train', 'Taxi/Cab', 'Ride-sharing', 'Walking']
    
    # Cities
    cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 'Pune']
    
    # Generate data
    data = []
    
    for city in cities:
        for mode in transport_modes:
            for time in time_periods:
                # Base safety score (1-10, higher means safer)
                base_safety = np.random.uniform(3, 9)
                
                # Adjust based on time
                time_factor = {
                    'Early Morning (5-8am)': 0.8,
                    'Morning (8-11am)': 0.9,
                    'Afternoon (11am-2pm)': 0.95,
                    'Evening (2-5pm)': 0.85,
                    'Night (5-8pm)': 0.7,
                    'Late Night (8-11pm)': 0.5,
                    'Very Late (11pm-5am)': 0.3
                }
                
                # Adjust based on transport mode
                mode_factor = {
                    'Bus': 0.7,
                    'Metro/Subway': 0.85,
                    'Train': 0.6,
                    'Taxi/Cab': 0.8,
                    'Ride-sharing': 0.75,
                    'Walking': 0.4
                }
                
                safety_score = base_safety * time_factor[time] * mode_factor[mode]
                
                # Generate number of incidents (inverse relationship with safety score)
                incidents = int(np.random.poisson(20 / (safety_score + 1)) * 10)
                
                # Generate satisfaction ratings
                satisfaction = np.random.normal(safety_score * 1.5, 1)
                satisfaction = max(1, min(10, satisfaction))
                
                # Generate reporting rate
                reporting_rate = np.random.uniform(20, 60) if safety_score < 5 else np.random.uniform(40, 80)
                
                data.append({
                    'City': city,
                    'Transport_Mode': mode,
                    'Time_Period': time,
                    'Safety_Score': round(safety_score, 2),
                    'Incidents_Reported': incidents,
                    'Satisfaction_Rating': round(satisfaction, 2),
                    'Reporting_Rate': round(reporting_rate, 2),
                    'Date': datetime.now().date()
                })
    
    return pd.DataFrame(data)

# Load data
df = generate_safety_data()

# Sidebar filters
st.sidebar.header("🔍 Filter Data")
selected_cities = st.sidebar.multiselect(
    "Select Cities",
    options=df['City'].unique(),
    default=df['City'].unique()[:3]
)

selected_modes = st.sidebar.multiselect(
    "Select Transport Modes",
    options=df['Transport_Mode'].unique(),
    default=df['Transport_Mode'].unique()[:4]
)

selected_times = st.sidebar.multiselect(
    "Select Time Periods",
    options=df['Time_Period'].unique(),
    default=['Night (5-8pm)', 'Late Night (8-11pm)', 'Very Late (11pm-5am)']
)

# Filter data based on selection
filtered_df = df[
    (df['City'].isin(selected_cities)) &
    (df['Transport_Mode'].isin(selected_modes)) &
    (df['Time_Period'].isin(selected_times))
]

# Main content area
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview Dashboard", 
    "🚇 Transport Mode Analysis", 
    "⏰ Time-based Analysis",
    "📍 City-wise Comparison",
    "📈 Trends & Insights"
])

# Tab 1: Overview Dashboard
with tab1:
    st.header("Overall Safety Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_safety = filtered_df['Safety_Score'].mean()
        st.metric(
            label="Average Safety Score",
            value=f"{avg_safety:.1f}/10",
            delta="0.5" if avg_safety > 5 else "-0.3"
        )
    
    with col2:
        total_incidents = filtered_df['Incidents_Reported'].sum()
        st.metric(
            label="Total Incidents",
            value=f"{total_incidents:,}",
            delta="-5.2%" if total_incidents < 5000 else "+2.1%"
        )
    
    with col3:
        avg_satisfaction = filtered_df['Satisfaction_Rating'].mean()
        st.metric(
            label="Avg Satisfaction",
            value=f"{avg_satisfaction:.1f}/10",
            delta="0.3"
        )
    
    with col4:
        avg_reporting = filtered_df['Reporting_Rate'].mean()
        st.metric(
            label="Reporting Rate",
            value=f"{avg_reporting:.1f}%",
            delta="2.1%"
        )
    
    st.markdown("---")
    
    # Safety heatmap
    st.subheader("Safety Score Heatmap by City and Transport Mode")
    
    # Create pivot table for heatmap
    pivot_heatmap = filtered_df.pivot_table(
        values='Safety_Score',
        index='City',
        columns='Transport_Mode',
        aggfunc='mean'
    )
    
    fig, ax = plt.subplots(figsize=(12, 6))
    sns.heatmap(pivot_heatmap, annot=True, fmt='.2f', cmap='RdYlGn', center=5,
                linewidths=1, cbar_kws={'label': 'Safety Score'})
    plt.title('Safety Score Heatmap by City and Transport Mode')
    plt.tight_layout()
    st.pyplot(fig)
    
    # Incident distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Incidents by Transport Mode")
        incidents_by_mode = filtered_df.groupby('Transport_Mode')['Incidents_Reported'].sum().sort_values()
        
        fig, ax = plt.subplots(figsize=(10, 6))
        colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(incidents_by_mode)))
        incidents_by_mode.plot(kind='barh', color=colors, ax=ax)
        ax.set_xlabel('Number of Incidents')
        ax.set_title('Total Reported Incidents by Transport Mode')
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.subheader("Safety Score Distribution")
        fig, ax = plt.subplots(figsize=(10, 6))
        filtered_df['Safety_Score'].plot(kind='hist', bins=20, edgecolor='black', 
                                          color='skyblue', alpha=0.7, ax=ax)
        ax.axvline(filtered_df['Safety_Score'].mean(), color='red', 
                   linestyle='--', linewidth=2, label=f'Mean: {filtered_df["Safety_Score"].mean():.2f}')
        ax.set_xlabel('Safety Score')
        ax.set_ylabel('Frequency')
        ax.set_title('Distribution of Safety Scores')
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig)

# Tab 2: Transport Mode Analysis
with tab2:
    st.header("Transport Mode Safety Analysis")
    
    # Select transport mode for detailed analysis
    selected_mode_detail = st.selectbox(
        "Select Transport Mode for Detailed Analysis",
        options=filtered_df['Transport_Mode'].unique()
    )
    
    mode_df = filtered_df[filtered_df['Transport_Mode'] == selected_mode_detail]
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Safety by city for selected mode
        st.subheader(f"Safety Score by City - {selected_mode_detail}")
        fig, ax = plt.subplots(figsize=(10, 6))
        city_safety = mode_df.groupby('City')['Safety_Score'].mean().sort_values()
        
        # Color code based on safety score
        colors = ['red' if x < 4 else 'orange' if x < 6 else 'yellow' if x < 8 else 'green' 
                  for x in city_safety.values]
        
        city_safety.plot(kind='bar', color=colors, ax=ax)
        ax.set_ylabel('Average Safety Score')
        ax.set_title(f'Safety Scores for {selected_mode_detail} by City')
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        # Time-based safety for selected mode
        st.subheader(f"Safety by Time - {selected_mode_detail}")
        time_safety = mode_df.groupby('Time_Period')['Safety_Score'].mean()
        
        fig, ax = plt.subplots(figsize=(10, 6))
        time_safety.plot(kind='line', marker='o', linewidth=2, markersize=8, ax=ax)
        ax.fill_between(time_safety.index, time_safety.values, alpha=0.3)
        ax.set_ylabel('Safety Score')
        ax.set_title(f'Safety Scores Throughout the Day - {selected_mode_detail}')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    # Reporting rate analysis
    st.subheader(f"Incident Reporting Rate - {selected_mode_detail}")
    
    fig, ax = plt.subplots(figsize=(12, 6))
    reporting_data = mode_df.groupby('City')[['Reporting_Rate', 'Incidents_Reported']].mean()
    
    x = np.arange(len(reporting_data.index))
    width = 0.35
    
    ax.bar(x - width/2, reporting_data['Reporting_Rate'], width, label='Reporting Rate (%)', color='skyblue')
    ax.bar(x + width/2, reporting_data['Incidents_Reported']/100, width, label='Incidents (scaled)', color='salmon')
    
    ax.set_xlabel('City')
    ax.set_ylabel('Percentage / Scaled Incidents')
    ax.set_title(f'Reporting Rate vs Incidents - {selected_mode_detail}')
    ax.set_xticks(x)
    ax.set_xticklabels(reporting_data.index, rotation=45)
    ax.legend()
    plt.tight_layout()
    st.pyplot(fig)

# Tab 3: Time-based Analysis
with tab3:
    st.header("Time-based Safety Analysis")
    
    # Time period selector
    selected_time_detail = st.selectbox(
        "Select Time Period for Detailed Analysis",
        options=filtered_df['Time_Period'].unique()
    )
    
    time_df = filtered_df[filtered_df['Time_Period'] == selected_time_detail]
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Radar chart for transport modes
        st.subheader(f"Safety by Transport Mode - {selected_time_detail}")
        
        mode_safety = time_df.groupby('Transport_Mode')['Safety_Score'].mean()
        
        # Create radar chart
        categories = mode_safety.index.tolist()
        values = mode_safety.values.tolist()
        
        # Repeat first value to close the radar chart
        values += values[:1]
        categories += categories[:1]
        
        fig = go.Figure(data=go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            marker=dict(color='rgba(255, 75, 75, 0.8)'),
            name='Safety Score'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 10]
                )),
            showlegend=False,
            title=f'Safety Scores by Transport Mode - {selected_time_detail}',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # City comparison for selected time
        st.subheader(f"City-wise Safety - {selected_time_detail}")
        
        city_safety_time = time_df.groupby('City')['Safety_Score'].mean().sort_values()
        
        fig, ax = plt.subplots(figsize=(10, 6))
        city_safety_time.plot(kind='barh', color='lightcoral', ax=ax)
        ax.set_xlabel('Safety Score')
        ax.set_title(f'Safety Scores by City - {selected_time_detail}')
        plt.tight_layout()
        st.pyplot(fig)
    
    # Time progression analysis
    st.subheader("Safety Score Progression Throughout the Day")
    
    # Prepare data for line chart
    time_progression = filtered_df.groupby(['Time_Period', 'City'])['Safety_Score'].mean().reset_index()
    
    # Create time order for proper plotting
    time_order = ['Early Morning (5-8am)', 'Morning (8-11am)', 'Afternoon (11am-2pm)', 
                  'Evening (2-5pm)', 'Night (5-8pm)', 'Late Night (8-11pm)', 'Very Late (11pm-5am)']
    time_progression['Time_Period'] = pd.Categorical(time_progression['Time_Period'], 
                                                      categories=time_order, ordered=True)
    time_progression = time_progression.sort_values('Time_Period')
    
    fig = px.line(time_progression, x='Time_Period', y='Safety_Score', color='City',
                  title='Safety Score Trends Throughout the Day by City',
                  markers=True)
    fig.update_layout(xaxis_title="Time Period", yaxis_title="Safety Score")
    st.plotly_chart(fig, use_container_width=True)

# Tab 4: City-wise Comparison
with tab4:
    st.header("City-wise Safety Analysis")
    
    # Select cities for comparison
    compare_cities = st.multiselect(
        "Select Cities to Compare",
        options=filtered_df['City'].unique(),
        default=filtered_df['City'].unique()[:4]
    )
    
    if compare_cities:
        city_compare_df = filtered_df[filtered_df['City'].isin(compare_cities)]
        
        # City comparison metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            safest_city = city_compare_df.groupby('City')['Safety_Score'].mean().idxmax()
            safest_score = city_compare_df.groupby('City')['Safety_Score'].mean().max()
            st.metric("Safest City", safest_city, f"{safest_score:.2f}/10")
        
        with col2:
            most_incidents_city = city_compare_df.groupby('City')['Incidents_Reported'].sum().idxmax()
            most_incidents = city_compare_df.groupby('City')['Incidents_Reported'].sum().max()
            st.metric("Most Incidents", most_incidents_city, f"{most_incidents:,}")
        
        with col3:
            best_reporting = city_compare_df.groupby('City')['Reporting_Rate'].mean().idxmax()
            best_rate = city_compare_df.groupby('City')['Reporting_Rate'].mean().max()
            st.metric("Best Reporting", best_reporting, f"{best_rate:.1f}%")
        
        # City comparison charts
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Safety Score by Transport Mode', 'Total Incidents by Mode',
                           'Satisfaction Rating', 'Reporting Rate by City'),
            specs=[[{'type': 'bar'}, {'type': 'bar'}],
                   [{'type': 'bar'}, {'type': 'bar'}]]
        )
        
        # Safety score by transport mode
        safety_by_mode = city_compare_df.pivot_table(
            values='Safety_Score', index='Transport_Mode', columns='City', aggfunc='mean'
        )
        
        for city in compare_cities:
            fig.add_trace(
                go.Bar(name=city, x=safety_by_mode.index, y=safety_by_mode[city]),
                row=1, col=1
            )
        
        # Incidents by mode
        incidents_by_mode = city_compare_df.pivot_table(
            values='Incidents_Reported', index='Transport_Mode', columns='City', aggfunc='sum'
        )
        
        for city in compare_cities:
            fig.add_trace(
                go.Bar(name=city, x=incidents_by_mode.index, y=incidents_by_mode[city]),
                row=1, col=2
            )
        
        # Satisfaction rating
        satisfaction_by_mode = city_compare_df.pivot_table(
            values='Satisfaction_Rating', index='Transport_Mode', columns='City', aggfunc='mean'
        )
        
        for city in compare_cities:
            fig.add_trace(
                go.Bar(name=city, x=satisfaction_by_mode.index, y=satisfaction_by_mode[city]),
                row=2, col=1
            )
        
        # Reporting rate
        reporting_by_city = city_compare_df.groupby('City')['Reporting_Rate'].mean()
        fig.add_trace(
            go.Bar(x=reporting_by_city.index, y=reporting_by_city.values,
                  marker_color=['lightgreen', 'lightblue', 'lightcoral', 'lightyellow'][:len(compare_cities)]),
            row=2, col=2
        )
        
        fig.update_layout(height=800, showlegend=True, title_text="City-wise Comparison Dashboard")
        fig.update_xaxes(tickangle=45)
        
        st.plotly_chart(fig, use_container_width=True)

# Tab 5: Trends & Insights
with tab5:
    st.header("Key Insights and Recommendations")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📈 Safety Trends Analysis")
        
        # Correlation matrix
        st.write("**Correlation between Safety Metrics:**")
        numeric_cols = ['Safety_Score', 'Incidents_Reported', 'Satisfaction_Rating', 'Reporting_Rate']
        corr_matrix = filtered_df[numeric_cols].corr()
        
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, ax=ax)
        plt.title('Correlation Matrix of Safety Metrics')
        st.pyplot(fig)
        
        # Scatter plot
        st.write("**Relationship between Safety Score and Satisfaction:**")
        fig, ax = plt.subplots(figsize=(10, 6))
        scatter = ax.scatter(filtered_df['Safety_Score'], filtered_df['Satisfaction_Rating'],
                           c=filtered_df['Reporting_Rate'], cmap='viridis', alpha=0.6, s=100)
        ax.set_xlabel('Safety Score')
        ax.set_ylabel('Satisfaction Rating')
        ax.set_title('Safety Score vs Satisfaction (colored by Reporting Rate)')
        plt.colorbar(scatter, label='Reporting Rate (%)')
        st.pyplot(fig)
    
    with col2:
        st.subheader("💡 Key Findings")
        
        # Top findings
        st.info("""
        **🔴 High-Risk Areas:**
        - Late night hours show consistently low safety scores
        - Walking and train travel are perceived as least safe
        - Reporting rates are lowest in high-risk areas
        """)
        
        st.success("""
        **🟢 Positive Indicators:**
        - Metro/subway systems have highest safety ratings
        - Morning hours show best safety perception
        - Cities with better reporting have higher satisfaction
        """)
        
        st.warning("""
        **📋 Recommendations:**
        1. Increase security presence during late hours
        2. Improve lighting at transport hubs
        3. Enhance emergency response systems
        4. Launch safety awareness campaigns
        5. Implement real-time tracking features
        """)
    
    # Summary statistics
    st.subheader("📊 Summary Statistics")
    
    summary_stats = filtered_df.groupby('City').agg({
        'Safety_Score': ['mean', 'min', 'max'],
        'Incidents_Reported': 'sum',
        'Satisfaction_Rating': 'mean',
        'Reporting_Rate': 'mean'
    }).round(2)
    
    summary_stats.columns = ['Avg Safety', 'Min Safety', 'Max Safety', 
                            'Total Incidents', 'Avg Satisfaction', 'Avg Reporting Rate']
    st.dataframe(summary_stats, use_container_width=True)
    
    # Download data option
    st.subheader("📥 Download Data")
    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv,
        file_name=f"women_safety_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: gray; padding: 1rem;'>
        <p>🚺 Women's Public Transport Safety Analysis Dashboard | Data updated: {} </p>
        <p>Made with ❤️ using Streamlit, Python, and Data Visualization</p>
    </div>
""".format(datetime.now().strftime("%Y-%m-%d")), unsafe_allow_html=True)
