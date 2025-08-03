# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
from datetime import datetime
import os

# Meridian + TFP imports (make sure meridian is installed from GitHub)
from meridian import constants
from meridian.data import load
from meridian.model import model
from meridian.model import spec
from meridian.model import prior_distribution
import tensorflow_probability as tfp

# ---------- CONFIG -------------
INPUT_CSV = 'SRD_FINAL.csv'
OUT_DIR = 'output'
CLEANED_CSV = os.path.join(OUT_DIR, 'cleaned-mmm-data.csv')
MODEL_DIR = os.path.join(OUT_DIR, 'model')

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# ----------- DATA PREP --------------
print("Loading SRD_FINAL dataset...")
df = pd.read_csv(INPUT_CSV)

# Parse week as datetime
df['week'] = pd.to_datetime(df['week'], format='%d-%m-%Y')
df['channel'] = df['channel'].str.strip().str.title()

channels = ['Digital', 'Paid Search', 'Paid Social', 'Programmatic']

agg = df.groupby(['week', 'channel']).agg({
    'cost': 'sum',
    'impressions': 'sum',
    'clicks': 'sum',
    'sales': 'sum',
    'is_promotional': 'max',
    'is_adv': 'max'
}).reset_index()

spend_pivot = agg.pivot(index='week', columns='channel', values='cost').fillna(0)
impression_pivot = agg.pivot(index='week', columns='channel', values='impressions').fillna(0)
clicks_pivot = agg.pivot(index='week', columns='channel', values='clicks').fillna(0)

weekly_sales_promos = df.groupby('week').agg({
    'sales': 'sum',
    'is_promotional': 'max'
}).reset_index()

final_df = weekly_sales_promos.merge(spend_pivot, left_on='week', right_index=True, how='left')
final_df = final_df.merge(impression_pivot, left_on='week', right_index=True, how='left', suffixes=('', '_impressions'))
final_df = final_df.merge(clicks_pivot, left_on='week', right_index=True, how='left', suffixes=('', '_clicks'))

for ch in channels:
    final_df.rename(columns={ch: f"{ch.lower().replace(' ', '_')}_spend"}, inplace=True)
    final_df.rename(columns={f"{ch}_impressions": f"{ch.lower().replace(' ', '_')}_impressions"}, inplace=True)
    final_df.rename(columns={f"{ch}_clicks": f"{ch.lower().replace(' ', '_')}_clicks"}, inplace=True)

final_df['date_week'] = final_df['week'].dt.strftime('%Y-%m-%d')
final_df['date_month'] = final_df['week'].dt.month
final_df['date_quarter'] = final_df['week'].dt.quarter
final_df['campaign_promotional'] = final_df['is_promotional'].astype(int)

# Campaign_advertising: max of is_adv per week (regardless of channel)
weekly_adv = df.groupby('week')['is_adv'].max().reset_index()
final_df = final_df.merge(weekly_adv, on='week', how='left')
final_df.rename(columns={'is_adv': 'campaign_advertising'}, inplace=True)

# Filter for analysis date window
start_date = pd.to_datetime('2022-04-10')
final_df = final_df[final_df['week'] >= start_date].copy()
final_df.sort_values('date_week', inplace=True)

print("Data loaded and preprocessed. Sample:")
print(final_df.head(3))

# ----- SELECT VARIABLE CONTROLS DYNAMICALLY (auto drop nonvarying!) -------
control_cols = ['date_month', 'date_quarter', 'campaign_promotional', 'campaign_advertising']
varying_controls = [col for col in control_cols if final_df[col].nunique() > 1]
print(f"Control variables used in the model: {varying_controls}")

# ---- MEDIA/SPEND COLUMN LOGIC -----
spend_cols = [f"{ch.lower().replace(' ', '_')}_spend" for ch in channels if f"{ch.lower().replace(' ', '_')}_spend" in final_df.columns]
impression_cols = [f"{ch.lower().replace(' ', '_')}_impressions" for ch in channels if f"{ch.lower().replace(' ', '_')}_impressions" in final_df.columns]

# Meridian mapping FIX: keys must be COL NAMES
media_to_channel = {col: ch for ch, col in zip(channels, impression_cols)}
media_spend_to_channel = {col: ch for ch, col in zip(channels, spend_cols)}

print("media_to_channel mapping:", media_to_channel)
print("media_spend_to_channel mapping:", media_spend_to_channel)

# ----- SAVE CLEANED DATA -----
cols_to_save = ['date_week', 'sales'] + varying_controls + spend_cols + impression_cols
final_df[cols_to_save].to_csv(CLEANED_CSV, index=False)
print(f"Cleaned data saved at: {CLEANED_CSV}")

# ---------- MERIDIAN INPUT -------------
coord_to_columns = load.CoordToColumns(
    time='date_week',
    controls=varying_controls,
    kpi='sales',
    media=impression_cols,
    media_spend=spend_cols,
    non_media_treatments=None
)

loader = load.CsvDataLoader(
    csv_path=CLEANED_CSV,
    kpi_type='revenue',
    coord_to_columns=coord_to_columns,
    media_to_channel=media_to_channel,
    media_spend_to_channel=media_spend_to_channel
)
data = loader.load()

# ---------- MODEL -------------
roi_mu = 0.2
roi_sigma = 0.9

prior = prior_distribution.PriorDistribution(
    roi_m=tfp.distributions.LogNormal(roi_mu, roi_sigma, name=constants.ROI_M)
)

model_spec = spec.ModelSpec(
    prior=prior,
    hill_before_adstock=False,
    max_lag=3,
    paid_media_prior_type='roi',
    roi_calibration_period=None,
    knots=4,
    baseline_geo=None,
    control_population_scaling_id=None
)

mmm_model = model.Meridian(input_data=data, model_spec=model_spec)
print("Sampling prior...")
mmm_model.sample_prior(2000)
print("Sampling posterior (may take several minutes)...")
mmm_model.sample_posterior(n_chains=8, n_adapt=2000, n_burnin=1000, n_keep=1000, seed=291)

# ----------- SAVE MODEL -------------
today_str = datetime.now().strftime('%Y%m%d')
model_file_path = os.path.join(MODEL_DIR, f'meridian-model-{today_str}.pkl')
model.save_mmm(mmm=mmm_model, file_path=model_file_path)
print(f"Model saved to: {model_file_path}")

# ------------- FINAL SUMMARY --------------
print("\nData summary:")
print(f"Date range: {final_df['date_week'].min()} to {final_df['date_week'].max()}")
print(f"Total weeks: {final_df.shape[0]}")
print(f"Total sales: {final_df['sales'].sum():,.2f}")
print(f"Channels: {channels}")
for ch in channels:
    sp = final_df.get(f"{ch.lower().replace(' ', '_')}_spend", pd.Series([])).sum()
    imp = final_df.get(f"{ch.lower().replace(' ', '_')}_impressions", pd.Series([])).sum()
    print(f"  {ch}: Total Spend = {sp:,.2f}, Total Impressions = {imp:,.0f}")

print("Done.")
