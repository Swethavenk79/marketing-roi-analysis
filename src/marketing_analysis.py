"""
Marketing Channel ROI & Funnel Analysis

This script performs comprehensive marketing analysis including:
- ROI, CAC, and ROAS computation per channel
- Last-click attribution modeling
- Budget reallocation recommendations
- Visualization generation
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime

# Set visualization style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


def load_and_validate_data(filepath):
    """
    Load marketing data with comprehensive input validation.
    Raises clear errors if required columns are missing.
    """
    required_columns = [
        'date', 'channel', 'impressions', 'clicks', 
        'spend', 'conversions', 'revenue_attributed', 
        'campaign_id', 'region'
    ]
    
    try:
        df = pd.read_csv(filepath)
    except FileNotFoundError:
        raise FileNotFoundError(
            f"❌ Data file not found: {filepath}\n"
            f"   Run: python data/generate_marketing_data.py"
        )
    
    # Check for missing columns
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(
            f"❌ Missing required columns in {filepath}:\n"
            f"   {', '.join(missing_columns)}\n"
            f"   Expected columns: {', '.join(required_columns)}"
        )
    
    # Validate data types and ranges
    df['date'] = pd.to_datetime(df['date'])
    
    # Check for negative values where inappropriate
    numeric_cols = ['impressions', 'clicks', 'spend', 'conversions', 'revenue_attributed']
    for col in numeric_cols:
        if (df[col] < 0).any():
            print(f"⚠️  Warning: Found negative values in '{col}' - setting to 0")
            df[col] = df[col].clip(lower=0)
    
    print(f"✅ Successfully loaded {len(df)} rows from {filepath}")
    return df


def compute_per_channel_metrics(df):
    """
    Compute comprehensive metrics per marketing channel.
    
    Metrics: CTR, Conversion Rate, CAC, ROAS, ROI%, Total Metrics
    """
    channel_metrics = df.groupby('channel').agg({
        'spend': 'sum',
        'conversions': 'sum',
        'revenue_attributed': 'sum',
        'impressions': 'sum',
        'clicks': 'sum',
        'campaign_id': 'count'  # Count of campaigns
    }).rename(columns={'campaign_id': 'campaigns'})
    
    # Calculate derived metrics
    channel_metrics['ctr'] = (
        channel_metrics['clicks'] / channel_metrics['impressions'] * 100
    ).round(2)
    
    channel_metrics['conversion_rate'] = (
        channel_metrics['conversions'] / channel_metrics['clicks'] * 100
    ).round(2)
    
    channel_metrics['cac'] = (
        channel_metrics['spend'] / channel_metrics['conversions']
    ).replace([np.inf, -np.inf], 0).round(2)
    
    channel_metrics['roas'] = (
        channel_metrics['revenue_attributed'] / channel_metrics['spend']
    ).replace([np.inf, -np.inf], 0).round(2)
    
    channel_metrics['roi_percent'] = (
        (channel_metrics['revenue_attributed'] - channel_metrics['spend']) 
        / channel_metrics['spend'] * 100
    ).replace([np.inf, -np.inf], 0).round(2)
    
    return channel_metrics


def flag_high_cac_channels(channel_metrics):
    """
    Flag channels where CAC is >50% above average.
    Returns a list of flagged channels with details.
    """
    avg_cac = channel_metrics['cac'].mean()
    threshold = avg_cac * 1.5
    
    flagged = channel_metrics[channel_metrics['cac'] > threshold]
    
    if not flagged.empty:
        print(f"\n⚠️  HIGH CAC ALERT (Avg CAC: ₹{avg_cac:.2f}, Threshold: ₹{threshold:.2f})")
        print("-" * 60)
        for channel in flagged.index:
            cac = flagged.loc[channel, 'cac']
            excess = ((cac / avg_cac - 1) * 100)
            print(f"   🔴 {channel}: CAC = ₹{cac:.2f} ({excess:.0f}% above average)")
    else:
        print(f"\n✅ All channels have CAC within 50% of average (₹{avg_cac:.2f})")
    
    return flagged


def compute_attribution_share(channel_metrics):
    """
    Simple last-click attribution: what % of total conversions
    does each channel drive?
    """
    total_conversions = channel_metrics['conversions'].sum()
    
    attribution = pd.DataFrame({
        'conversions': channel_metrics['conversions'],
        'attribution_share_pct': (
            channel_metrics['conversions'] / total_conversions * 100
        ).round(2)
    })
    
    return attribution


def generate_budget_recommendation(channel_metrics):
    """
    Generate budget reallocation recommendations based on ROI and CAC analysis.
    Recommends shifting 20% of budget from low performers to high performers.
    """
    total_spend = channel_metrics['spend'].sum()
    
    # Calculate current spend percentage
    current_pct = (channel_metrics['spend'] / total_spend * 100).round(1)
    
    # Score channels on multiple factors
    # Higher ROAS and ROI = higher score
    # Lower CAC (relative to others) = higher score
    
    # Normalize metrics for scoring (0-1 scale)
    roas_norm = (channel_metrics['roas'] - channel_metrics['roas'].min()) / \
                (channel_metrics['roas'].max() - channel_metrics['roas'].min() + 0.001)
    
    roi_norm = (channel_metrics['roi_percent'] - channel_metrics['roi_percent'].min()) / \
               (channel_metrics['roi_percent'].max() - channel_metrics['roi_percent'].min() + 0.001)
    
    # For CAC, lower is better, so invert
    cac_inv = 1 / (channel_metrics['cac'] + 1)  # Add 1 to avoid division by zero
    cac_norm = (cac_inv - cac_inv.min()) / (cac_inv.max() - cac_inv.min() + 0.001)
    
    # Composite score
    channel_metrics['score'] = (roas_norm * 0.4 + roi_norm * 0.4 + cac_norm * 0.2)
    
    # Sort by score
    ranked = channel_metrics.sort_values('score', ascending=False)
    
    # Generate recommendations
    recommendations = []
    
    # Top performers get increased allocation
    top_channels = ranked.head(2)
    bottom_channels = ranked.tail(2)
    
    for i, channel in enumerate(ranked.index):
        row = ranked.loc[channel]
        curr_pct = current_pct[channel]
        
        if channel in top_channels.index:
            # Increase budget
            new_pct = min(curr_pct * 1.2, curr_pct + 5)  # Cap increase at 5% points
            rationale = f"High ROI ({row['roi_percent']:.0f}%), strong ROAS ({row['roas']:.2f}x)"
        elif channel in bottom_channels.index and row['roi_percent'] < 20:
            # Decrease budget
            new_pct = max(curr_pct * 0.8, curr_pct - 3)  # Cap decrease at 3% points
            rationale = f"Underperforming ROI ({row['roi_percent']:.0f}%), high CAC (₹{row['cac']:.0f})"
        else:
            # Keep similar
            new_pct = curr_pct
            rationale = "Stable performance, maintain current level"
        
        recommendations.append({
            'channel': channel,
            'current_spend_pct': curr_pct,
            'recommended_spend_pct': round(new_pct, 1),
            'change': round(new_pct - curr_pct, 1),
            'rationale': rationale
        })
    
    # Normalize to ensure total is 100%
    rec_df = pd.DataFrame(recommendations)
    rec_df['recommended_spend_pct'] = (
        rec_df['recommended_spend_pct'] / rec_df['recommended_spend_pct'].sum() * 100
    ).round(1)
    
    return rec_df


def print_attribution_table(attribution):
    """Print formatted attribution share table."""
    print("\n📊 LAST-CLICK ATTRIBUTION SHARE")
    print("-" * 60)
    print(f"{'Channel':<20} {'Conversions':>12} {'Share %':>10}")
    print("-" * 60)
    
    for channel in attribution.sort_values('attribution_share_pct', ascending=False).index:
        conv = attribution.loc[channel, 'conversions']
        share = attribution.loc[channel, 'attribution_share_pct']
        print(f"{channel:<20} {conv:>12,} {share:>9.1f}%")
    
    total = attribution['conversions'].sum()
    print("-" * 60)
    print(f"{'TOTAL':<20} {total:>12,} {'100.0%':>10}")


def print_budget_recommendation_table(rec_df):
    """Print formatted budget reallocation table."""
    print("\n💰 BUDGET REALLOCATION RECOMMENDATION")
    print("-" * 80)
    print(f"{'Channel':<18} {'Current %':>11} {'→':>3} {'New %':>8} {'Change':>8} {'Rationale'}")
    print("-" * 80)
    
    for _, row in rec_df.iterrows():
        change_str = f"{row['change']:+.1f}%"
        change_emoji = "📈" if row['change'] > 0 else "📉" if row['change'] < 0 else "➡️"
        print(f"{row['channel']:<18} {row['current_spend_pct']:>10.1f}% {change_emoji} "
              f"{row['recommended_spend_pct']:>7.1f}% {change_str:>8} {row['rationale']}")
    
    print("-" * 80)
    print(f"\n💡 Strategy: Shift 20% of budget from low-ROI channels to high-ROI channels")


def create_roas_chart(channel_metrics, output_path):
    """Create ROAS by channel bar chart with color coding."""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Sort by ROAS
    data = channel_metrics.sort_values('roas', ascending=True)
    
    # Color: green if profitable (ROAS > 1), red if losing money
    colors = ['#27ae60' if roas > 1 else '#e74c3c' for roas in data['roas']]
    
    bars = ax.barh(data.index, data['roas'], color=colors, edgecolor='white', linewidth=1)
    
    # Add break-even line
    ax.axvline(x=1, color='#34495e', linestyle='--', linewidth=2, label='Break-even (ROAS = 1)')
    
    # Add value labels
    for bar, roas in zip(bars, data['roas']):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2, 
                f'{roas:.2f}x', va='center', fontweight='bold')
    
    ax.set_xlabel('ROAS (Revenue / Spend)', fontsize=12, fontweight='bold')
    ax.set_title('ROAS by Marketing Channel\n(Green = Profitable, Red = Losing Money)', 
                 fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='lower right')
    ax.set_xlim(0, max(data['roas']) * 1.2)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"📊 Saved: {output_path}")


def create_cac_chart(channel_metrics, output_path):
    """Create CAC comparison chart with average line."""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    data = channel_metrics.sort_values('cac', ascending=True)
    avg_cac = channel_metrics['cac'].mean()
    
    bars = ax.bar(data.index, data['cac'], color='#3498db', edgecolor='white', linewidth=1)
    
    # Add average line
    ax.axhline(y=avg_cac, color='#e74c3c', linestyle='--', linewidth=2, 
               label=f'Average CAC: ₹{avg_cac:.0f}')
    
    # Color bars above average differently
    for bar, cac in zip(bars, data['cac']):
        if cac > avg_cac:
            bar.set_color('#e67e22')
        # Add value labels
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + avg_cac*0.02, 
                f'₹{cac:.0f}', ha='center', fontweight='bold', fontsize=10)
    
    ax.set_ylabel('CAC (₹)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Channel', fontsize=12, fontweight='bold')
    ax.set_title('Customer Acquisition Cost by Channel', fontsize=14, fontweight='bold', pad=15)
    ax.legend()
    ax.set_ylim(0, max(data['cac']) * 1.15)
    plt.xticks(rotation=15, ha='right')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"📊 Saved: {output_path}")


def create_funnel_chart(channel_metrics, output_path):
    """Create conversion funnel chart showing Impressions → Clicks → Conversions."""
    fig, ax = plt.subplots(figsize=(12, 7))
    
    channels = channel_metrics.index.tolist()
    
    # Normalize to per-campaign averages for cleaner visualization
    impressions_norm = (channel_metrics['impressions'] / channel_metrics['campaigns']).round(0)
    clicks_norm = (channel_metrics['clicks'] / channel_metrics['campaigns']).round(0)
    conversions_norm = (channel_metrics['conversions'] / channel_metrics['campaigns']).round(0)
    
    x = np.arange(len(channels))
    width = 0.25
    
    # Create grouped bar chart
    bars1 = ax.bar(x - width, impressions_norm, width, label='Impressions', color='#9b59b6', alpha=0.9)
    bars2 = ax.bar(x, clicks_norm, width, label='Clicks', color='#3498db', alpha=0.9)
    bars3 = ax.bar(x + width, conversions_norm, width, label='Conversions', color='#27ae60', alpha=0.9)
    
    # Add value labels
    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{int(height):,}', ha='center', va='bottom', fontsize=8)
    
    ax.set_ylabel('Count (Per-Campaign Average)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Channel', fontsize=12, fontweight='bold')
    ax.set_title('Conversion Funnel: Impressions → Clicks → Conversions\n(Per-Campaign Averages)', 
                 fontsize=14, fontweight='bold', pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(channels, rotation=15, ha='right')
    ax.legend()
    ax.set_yscale('log')  # Log scale due to large differences
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"📊 Saved: {output_path}")


def main():
    """Main execution function."""
    print("=" * 70)
    print("   MARKETING CHANNEL ROI & FUNNEL ANALYSIS")
    print("   DTC Brand Marketing Performance Analysis - 2024")
    print("=" * 70)
    
    # Step 1: Load & Validate
    print("\n📥 STEP 1: Loading and Validating Data")
    print("-" * 70)
    df = load_and_validate_data('data/marketing.csv')
    
    # Step 2: Compute Per-Channel Metrics
    print("\n📊 STEP 2: Computing Per-Channel Metrics")
    print("-" * 70)
    channel_metrics = compute_per_channel_metrics(df)
    
    # Display metrics table
    display_cols = ['spend', 'conversions', 'revenue_attributed', 'ctr', 
                    'conversion_rate', 'cac', 'roas', 'roi_percent']
    print("\nMetrics Summary:")
    print(channel_metrics[display_cols].round(2))
    
    # Flag high CAC channels
    flagged = flag_high_cac_channels(channel_metrics)
    
    # Step 3: Attribution
    print("\n📊 STEP 3: Last-Click Attribution Analysis")
    print("-" * 70)
    attribution = compute_attribution_share(channel_metrics)
    print_attribution_table(attribution)
    
    # Step 4: Save Summary
    print("\n💾 STEP 4: Saving Channel Summary")
    print("-" * 70)
    
    # Ensure output directories exist
    os.makedirs('dashboard/data', exist_ok=True)
    os.makedirs('dashboard/static', exist_ok=True)
    
    # Save summary CSV
    summary_output = channel_metrics.copy()
    summary_output['attribution_share_pct'] = attribution['attribution_share_pct']
    summary_output.to_csv('dashboard/data/channel_summary.csv')
    print("✅ Saved: dashboard/data/channel_summary.csv")
    
    # Step 5: Create Charts
    print("\n📈 STEP 5: Generating Visualizations")
    print("-" * 70)
    
    create_roas_chart(channel_metrics, 'dashboard/static/roas_by_channel.png')
    create_cac_chart(channel_metrics, 'dashboard/static/cac_comparison.png')
    create_funnel_chart(channel_metrics, 'dashboard/static/conversion_funnel.png')
    
    # Step 6: Budget Reallocation
    print("\n💰 STEP 6: Budget Reallocation Recommendation")
    print("-" * 70)
    recommendations = generate_budget_recommendation(channel_metrics)
    print_budget_recommendation_table(recommendations)
    
    # Summary
    print("\n" + "=" * 70)
    print("   ANALYSIS COMPLETE")
    print("=" * 70)
    print(f"\n✅ Analyzed {len(df):,} campaigns across {df['channel'].nunique()} channels")
    print(f"✅ Total Spend: ₹{df['spend'].sum():,.0f}")
    print(f"✅ Total Revenue: ₹{df['revenue_attributed'].sum():,.0f}")
    print(f"✅ Overall ROAS: {df['revenue_attributed'].sum() / df['spend'].sum():.2f}x")
    print("\nNext step: Launch the dashboard with:")
    print("   streamlit run dashboard/streamlit_app.py")


if __name__ == '__main__':
    main()
