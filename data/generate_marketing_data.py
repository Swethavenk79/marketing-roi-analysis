"""
Generate realistic marketing data for ROI analysis project.
Produces 1,500+ rows of marketing campaign data across 5 channels.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

# Configuration
N_ROWS = 1500
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2024, 12, 31)

# Channel configurations (realistic marketing patterns)
CHANNEL_CONFIG = {
    'Paid Search': {
        'spend_mean': 8000,
        'spend_std': 2000,
        'impressions_mean': 50000,
        'ctr_mean': 0.035,  # 3.5% CTR
        'ctr_std': 0.005,
        'conv_rate_mean': 0.045,  # 4.5% conversion rate
        'conv_rate_std': 0.008,
        'revenue_per_conv_mean': 250,
        'revenue_per_conv_std': 50,
        'campaign_prefix': 'PS'
    },
    'Meta Ads': {
        'spend_mean': 7000,
        'spend_std': 2500,
        'impressions_mean': 120000,  # High impressions
        'ctr_mean': 0.012,  # 1.2% CTR - lower engagement
        'ctr_std': 0.003,
        'conv_rate_mean': 0.025,  # 2.5% conversion rate
        'conv_rate_std': 0.006,
        'revenue_per_conv_mean': 180,
        'revenue_per_conv_std': 40,
        'campaign_prefix': 'MA'
    },
    'Email': {
        'spend_mean': 200,  # Very low spend
        'spend_std': 50,
        'impressions_mean': 8000,  # Smaller reach
        'ctr_mean': 0.15,  # 15% open rate proxy
        'ctr_std': 0.02,
        'conv_rate_mean': 0.09,  # 9% conversion rate - the hidden gem
        'conv_rate_std': 0.015,
        'revenue_per_conv_mean': 120,
        'revenue_per_conv_std': 30,
        'campaign_prefix': 'EM'
    },
    'Influencer': {
        'spend_mean': 15000,  # High spend
        'spend_std': 8000,
        'impressions_mean': 80000,
        'ctr_mean': 0.025,
        'ctr_std': 0.015,  # High variance
        'conv_rate_mean': 0.018,  # 1.8% - quite low for the cost
        'conv_rate_std': 0.012,  # Very variable
        'revenue_per_conv_mean': 200,
        'revenue_per_conv_std': 100,
        'campaign_prefix': 'INF'
    },
    'Organic Social': {
        'spend_mean': 0,  # Zero spend
        'spend_std': 0,
        'impressions_mean': 15000,  # Steady organic reach
        'ctr_mean': 0.028,
        'ctr_std': 0.005,
        'conv_rate_mean': 0.03,  # 3% conversion rate
        'conv_rate_std': 0.007,
        'revenue_per_conv_mean': 150,
        'revenue_per_conv_std': 35,
        'campaign_prefix': 'ORG'
    }
}

REGIONS = ['Delhi NCR', 'Mumbai', 'Bangalore', 'Chennai', 'Hyderabad']


def generate_date_range(start, end, n):
    """Generate n random dates within range."""
    delta = (end - start).days
    return [start + timedelta(days=random.randint(0, delta)) for _ in range(n)]


def generate_campaign_id(channel, idx):
    """Generate unique campaign ID."""
    prefix = CHANNEL_CONFIG[channel]['campaign_prefix']
    return f"{prefix}_2024_{idx:04d}"


def add_underperforming_campaigns(df):
    """Add some campaigns that are clearly underwater (spend > revenue)."""
    underperforming_mask = (
        (df['channel'] == 'Influencer') &
        (df['spend'] > df['revenue_attributed'] * 2)
    )
    
    # Ensure at least a few clearly bad campaigns
    influencer_indices = df[df['channel'] == 'Influencer'].index.tolist()
    if len(influencer_indices) >= 5:
        bad_indices = random.sample(influencer_indices, 5)
        for idx in bad_indices:
            df.loc[idx, 'revenue_attributed'] = df.loc[idx, 'spend'] * 0.3
    
    return df


def generate_row(channel, idx):
    """Generate a single row of data for a given channel."""
    config = CHANNEL_CONFIG[channel]
    
    # Generate spend (with some variance, always >= 0)
    spend = max(0, np.random.normal(config['spend_mean'], config['spend_std']))
    
    # Generate impressions
    impressions = max(100, int(np.random.normal(
        config['impressions_mean'], 
        config['impressions_mean'] * 0.2
    )))
    
    # Calculate CTR and then clicks
    ctr = max(0.001, min(0.5, np.random.normal(
        config['ctr_mean'], 
        config['ctr_std']
    )))
    clicks = max(1, int(impressions * ctr))
    
    # Calculate conversion rate and then conversions
    conv_rate = max(0.001, min(0.5, np.random.normal(
        config['conv_rate_mean'],
        config['conv_rate_std']
    )))
    conversions = max(0, int(clicks * conv_rate))
    
    # Calculate revenue
    if conversions > 0:
        avg_revenue = np.random.normal(
            config['revenue_per_conv_mean'],
            config['revenue_per_conv_std']
        )
        revenue_attributed = max(0, conversions * avg_revenue)
    else:
        revenue_attributed = 0
    
    # Random date and region
    date = random.choice(generate_date_range(START_DATE, END_DATE, 1))
    region = random.choice(REGIONS)
    campaign_id = generate_campaign_id(channel, idx)
    
    return {
        'date': date.strftime('%Y-%m-%d'),
        'channel': channel,
        'impressions': impressions,
        'clicks': clicks,
        'spend': round(spend, 2),
        'conversions': conversions,
        'revenue_attributed': round(revenue_attributed, 2),
        'campaign_id': campaign_id,
        'region': region
    }


def main():
    """Generate the marketing dataset."""
    print("Generating marketing data...")
    
    # Distribute rows across channels (not perfectly equal)
    channel_distribution = {
        'Paid Search': int(N_ROWS * 0.28),
        'Meta Ads': int(N_ROWS * 0.25),
        'Email': int(N_ROWS * 0.15),
        'Influencer': int(N_ROWS * 0.22),
        'Organic Social': int(N_ROWS * 0.10)
    }
    
    all_rows = []
    idx = 1
    
    for channel, count in channel_distribution.items():
        print(f"  Generating {count} rows for {channel}...")
        for _ in range(count):
            row = generate_row(channel, idx)
            all_rows.append(row)
            idx += 1
    
    # Create DataFrame
    df = pd.DataFrame(all_rows)
    
    # Add some underperforming campaigns
    df = add_underperforming_campaigns(df)
    
    # Sort by date
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    
    # Save to CSV (in the data directory)
    output_path = os.path.join(os.path.dirname(__file__), 'marketing.csv')
    df.to_csv(output_path, index=False)
    
    print(f"\n✅ Generated {len(df)} rows of marketing data")
    print(f"📁 Saved to: {output_path}")
    
    # Print summary by channel
    print("\n📊 Channel Summary:")
    print("-" * 60)
    summary = df.groupby('channel').agg({
        'spend': 'sum',
        'conversions': 'sum',
        'revenue_attributed': 'sum',
        'impressions': 'sum',
        'clicks': 'sum'
    }).round(2)
    
    for channel in summary.index:
        s = summary.loc[channel]
        ctr = (s['clicks'] / s['impressions'] * 100) if s['impressions'] > 0 else 0
        conv_rate = (s['conversions'] / s['clicks'] * 100) if s['clicks'] > 0 else 0
        roas = s['revenue_attributed'] / s['spend'] if s['spend'] > 0 else float('inf')
        print(f"\n{channel}:")
        print(f"  Spend: ₹{s['spend']:,.0f}")
        print(f"  Conversions: {s['conversions']:,}")
        print(f"  Revenue: ₹{s['revenue_attributed']:,.0f}")
        print(f"  CTR: {ctr:.1f}%")
        print(f"  Conv Rate: {conv_rate:.1f}%")
        print(f"  ROAS: {roas:.2f}x")


if __name__ == '__main__':
    main()
