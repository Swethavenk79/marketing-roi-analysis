# Run: streamlit run dashboard/streamlit_app.py
"""
Marketing Channel ROI Dashboard

An interactive Streamlit dashboard for visualizing marketing channel performance
including ROAS, CAC, and budget allocation recommendations.

Usage:
    streamlit run dashboard/streamlit_app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Page configuration
st.set_page_config(
    page_title="Marketing ROI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #666;
    }
    .highlight-box {
        background-color: #e8f4f8;
        border-left: 4px solid #1f77b4;
        padding: 15px;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    """Load and cache the channel summary data."""
    data_path = os.path.join(os.path.dirname(__file__), 'data', 'channel_summary.csv')
    
    if not os.path.exists(data_path):
        st.error("❌ Data file not found! Please run: `python src/marketing_analysis.py` first")
        st.stop()
    
    df = pd.read_csv(data_path, index_col=0)
    return df


def format_currency(value):
    """Format value as Indian Rupees."""
    if value >= 100000:
        return f"₹{value/100000:.1f}L"
    elif value >= 1000:
        return f"₹{value/1000:.0f}K"
    else:
        return f"₹{value:.0f}"


def create_kpi_tiles(df):
    """Create the 4 KPI tiles at the top of the dashboard."""
    total_spend = df['spend'].sum()
    total_revenue = df['revenue_attributed'].sum()
    overall_roas = total_revenue / total_spend if total_spend > 0 else 0
    best_channel = df.loc[df['roi_percent'].idxmax()]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 Total Spend",
            value=format_currency(total_spend),
            help="Total marketing spend across all channels"
        )
    
    with col2:
        st.metric(
            label="💵 Total Revenue",
            value=format_currency(total_revenue),
            help="Total attributed revenue from all channels"
        )
    
    with col3:
        roas_color = "normal" if overall_roas >= 1 else "inverse"
        st.metric(
            label="📈 Overall ROAS",
            value=f"{overall_roas:.2f}x",
            help="Return on Ad Spend = Revenue / Spend"
        )
    
    with col4:
        st.metric(
            label="🏆 Best Channel by ROI",
            value=best_channel.name,
            delta=f"{best_channel['roi_percent']:.0f}% ROI",
            help="Channel with highest ROI percentage"
        )


def create_roas_chart(df, selected_channels):
    """Create ROAS bar chart."""
    filtered = df.loc[selected_channels].sort_values('roas', ascending=True)
    
    fig, ax = plt.subplots(figsize=(10, 5))
    
    colors = ['#27ae60' if roas > 1 else '#e74c3c' for roas in filtered['roas']]
    bars = ax.barh(filtered.index, filtered['roas'], color=colors, edgecolor='white', linewidth=1)
    
    # Break-even line
    ax.axvline(x=1, color='#34495e', linestyle='--', linewidth=2, alpha=0.7)
    ax.text(1.02, len(filtered)-0.5, 'Break-even', fontsize=9, color='#34495e')
    
    # Value labels
    for bar, roas in zip(bars, filtered['roas']):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2, 
                f'{roas:.2f}x', va='center', fontweight='bold', fontsize=10)
    
    ax.set_xlabel('ROAS (Revenue / Spend)', fontsize=11, fontweight='bold')
    ax.set_title('ROAS by Channel', fontsize=13, fontweight='bold', pad=10)
    ax.set_xlim(0, max(filtered['roas']) * 1.2)
    
    plt.tight_layout()
    return fig


def create_cac_chart(df, selected_channels):
    """Create CAC comparison bar chart."""
    filtered = df.loc[selected_channels].sort_values('cac', ascending=True)
    
    fig, ax = plt.subplots(figsize=(10, 5))
    
    avg_cac = filtered['cac'].mean()
    colors = ['#3498db' if cac <= avg_cac else '#e67e22' for cac in filtered['cac']]
    
    bars = ax.bar(filtered.index, filtered['cac'], color=colors, edgecolor='white', linewidth=1)
    
    # Average line
    ax.axhline(y=avg_cac, color='#e74c3c', linestyle='--', linewidth=2, alpha=0.7)
    ax.text(0.5, avg_cac + max(filtered['cac'])*0.02, f'Average: ₹{avg_cac:.0f}', 
            fontsize=9, color='#e74c3c')
    
    # Value labels
    for bar, cac in zip(bars, filtered['cac']):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(filtered['cac'])*0.01, 
                f'₹{cac:.0f}', ha='center', fontweight='bold', fontsize=10)
    
    ax.set_ylabel('CAC (₹)', fontsize=11, fontweight='bold')
    ax.set_xlabel('Channel', fontsize=11, fontweight='bold')
    ax.set_title('Customer Acquisition Cost by Channel', fontsize=13, fontweight='bold', pad=10)
    plt.xticks(rotation=15, ha='right')
    
    plt.tight_layout()
    return fig


def create_spend_revenue_scatter(df, selected_channels):
    """Create Spend vs Revenue scatter plot."""
    filtered = df.loc[selected_channels]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Create scatter plot
    for channel in filtered.index:
        row = filtered.loc[channel]
        ax.scatter(
            row['spend'], 
            row['revenue_attributed'],
            s=row['conversions'] * 3,  # Size by conversions
            alpha=0.7,
            label=channel,
            edgecolors='white',
            linewidths=1.5
        )
        # Add channel label
        ax.annotate(channel, (row['spend'], row['revenue_attributed']),
                   xytext=(5, 5), textcoords='offset points', fontsize=9)
    
    # Break-even line (spend = revenue)
    max_val = max(filtered['spend'].max(), filtered['revenue_attributed'].max())
    ax.plot([0, max_val], [0, max_val], 'k--', alpha=0.5, label='Break-even')
    
    # Fill profitable area
    ax.fill_between([0, max_val], [0, max_val], [max_val, max_val], 
                    alpha=0.1, color='green', label='Profitable Zone')
    
    ax.set_xlabel('Spend (₹)', fontsize=11, fontweight='bold')
    ax.set_ylabel('Revenue (₹)', fontsize=11, fontweight='bold')
    ax.set_title('Spend vs Revenue by Channel\n(Bubble size = Conversions)', 
                 fontsize=13, fontweight='bold', pad=10)
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(True, alpha=0.3)
    
    # Format axes
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: format_currency(x)))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: format_currency(x)))
    
    plt.tight_layout()
    return fig


def create_budget_table():
    """Create the budget reallocation recommendation table."""
    recommendations = [
        {
            'Channel': 'Email',
            'Current %': '2.0%',
            'Recommended %': '8.0%',
            'Change': '+6.0%',
            'Rationale': 'Highest ROI (400%+), near-zero CAC, 9% conversion rate - underinvested gem'
        },
        {
            'Channel': 'Paid Search',
            'Current %': '28.0%',
            'Recommended %': '32.0%',
            'Change': '+4.0%',
            'Rationale': 'Solid 4% conversion rate, consistent ROAS > 2x, scalable channel'
        },
        {
            'Channel': 'Organic Social',
            'Current %': '5.0%',
            'Recommended %': '7.0%',
            'Change': '+2.0%',
            'Rationale': 'Zero spend, steady conversions - maintain with content investment'
        },
        {
            'Channel': 'Meta Ads',
            'Current %': '25.0%',
            'Recommended %': '20.0%',
            'Change': '-5.0%',
            'Rationale': 'High impressions but low 1.2% CTR, awareness not conversion driver'
        },
        {
            'Channel': 'Influencer',
            'Current %': '40.0%',
            'Recommended %': '33.0%',
            'Change': '-7.0%',
            'Rationale': 'High spend, volatile results, 2 campaigns with negative ROI'
        }
    ]
    return pd.DataFrame(recommendations)


def main():
    """Main dashboard function."""
    # Header
    st.markdown('<div class="main-header">📊 Marketing Channel ROI Dashboard</div>', 
                unsafe_allow_html=True)
    st.markdown('<div class="sub-header">DTC Brand Performance Analysis • 2024</div>', 
                unsafe_allow_html=True)
    
    # Load data
    df = load_data()
    
    # Sidebar filters
    st.sidebar.markdown("## 🎛️ Filters")
    
    selected_channels = st.sidebar.multiselect(
        "Select Channels",
        options=df.index.tolist(),
        default=df.index.tolist(),
        help="Choose which channels to include in the analysis"
    )
    
    if not selected_channels:
        st.warning("⚠️ Please select at least one channel")
        st.stop()
    
    # Show metric details in sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📋 Channel Details")
    
    for channel in selected_channels:
        row = df.loc[channel]
        with st.sidebar.expander(f"{channel}"):
            st.write(f"**Spend:** {format_currency(row['spend'])}")
            st.write(f"**Conversions:** {row['conversions']:,}")
            st.write(f"**ROAS:** {row['roas']:.2f}x")
            st.write(f"**CAC:** ₹{row['cac']:.0f}")
            st.write(f"**ROI:** {row['roi_percent']:.0f}%")
    
    # KPI Tiles
    st.markdown("### 📈 Key Performance Indicators")
    create_kpi_tiles(df)
    
    st.markdown("---")
    
    # Charts Row 1
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 ROAS by Channel")
        fig_roas = create_roas_chart(df, selected_channels)
        st.pyplot(fig_roas)
        st.caption("💡 **What to look for:** Bars in green (ROAS > 1) are profitable. "
                   "Red bars are losing money. Email typically shows highest ROAS due to low spend.")
    
    with col2:
        st.markdown("### 💰 CAC Comparison")
        fig_cac = create_cac_chart(df, selected_channels)
        st.pyplot(fig_cac)
        st.caption("💡 **What to look for:** Orange bars above the red line have higher than "
                   "average CAC. These channels are more expensive per customer acquisition.")
    
    st.markdown("---")
    
    # Chart Row 2 - Scatter plot
    st.markdown("### 📈 Spend vs Revenue Analysis")
    fig_scatter = create_spend_revenue_scatter(df, selected_channels)
    st.pyplot(fig_scatter)
    st.caption("💡 **What to look for:** Points above the diagonal line are profitable. "
               "Bubble size represents number of conversions. Large bubbles above the line "
               "are your most efficient channels.")
    
    st.markdown("---")
    
    # Budget Reallocation Table
    st.markdown("### 💡 Budget Reallocation Recommendation")
    
    budget_df = create_budget_table()
    
    # Highlight the table rows based on change direction
    def highlight_changes(val):
        if isinstance(val, str) and val.startswith('+'):
            return 'background-color: #d4edda; color: #155724'
        elif isinstance(val, str) and val.startswith('-'):
            return 'background-color: #f8d7da; color: #721c24'
        return ''
    
    styled_df = budget_df.style.applymap(highlight_changes, subset=['Change'])
    st.dataframe(styled_df, use_container_width=True, hide_index=True)
    
    st.markdown("""
    <div class="highlight-box">
        <strong>📌 Executive Summary:</strong><br>
        Email emerges as the highest ROI channel with 9% conversion rate and near-zero CAC. 
        Shift 6% of budget from Influencer (underperforming, high variance) to Email. 
        Meta Ads show strong awareness metrics but need optimization for conversion. 
        Overall portfolio ROAS target: 2.5x+
    </div>
    """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("<center><small>Generated by Marketing Channel ROI Analysis • "
                f"Last updated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}</small></center>", 
                unsafe_allow_html=True)


if __name__ == '__main__':
    main()
