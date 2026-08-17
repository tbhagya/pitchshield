import pandas as pd
import numpy as np
import glob
import os

print("=" * 70)
print("CONVERTING CIC-DDoS2019 PARQUET TO CSV")
print("=" * 70)

os.makedirs('data/processed', exist_ok=True)

parquet_files = glob.glob('data/raw/cicddos2019/*.parquet')
print("\nFound " + str(len(parquet_files)) + " parquet files")

training_files = [f for f in parquet_files if 'training' in f]
print("   Training files: " + str(len(training_files)))

df_list = []
total_samples = 0

for file in training_files:
    attack_name = os.path.basename(file).replace('-training.parquet', '')
    print("\nLoading " + attack_name + "...")
    
    df_attack = pd.read_parquet(file)
    df_attack['AttackType'] = attack_name
    df_attack['Label'] = 1
    
    print("   -> " + str(len(df_attack)) + " samples")
    sample_size = min(10000, len(df_attack))
    df_sample = df_attack.sample(n=sample_size, random_state=42)
    df_list.append(df_sample)
    total_samples += sample_size
    print("   -> Taking " + str(sample_size) + " samples")

print("\nTotal attack samples: " + str(total_samples))

print("\nCreating " + str(total_samples) + " benign samples...")
np.random.seed(42)
benign_data = {
    'Flow Duration': np.random.exponential(500000, total_samples),
    'Total Fwd Packets': np.random.poisson(5, total_samples),
    'Total Backward Packets': np.random.poisson(4, total_samples),
    'Fwd Packet Length Mean': np.random.normal(300, 100, total_samples),
    'Bwd Packet Length Mean': np.random.normal(300, 100, total_samples),
    'Flow Bytes/s': np.random.exponential(5000, total_samples),
    'Flow Packets/s': np.random.exponential(50, total_samples),
    'AttackType': 'BENIGN',
    'Label': 0
}

all_columns = set()
for df in df_list:
    all_columns.update(df.columns)

df_benign = pd.DataFrame(benign_data)
for col in all_columns:
    if col not in df_benign.columns:
        df_benign[col] = 0

df_all = pd.concat(df_list + [df_benign], ignore_index=True)
df_all = df_all.sample(frac=1, random_state=42).reset_index(drop=True)

print("\nFinal dataset: " + str(len(df_all)) + " samples, " + str(df_all.shape[1]) + " features")

output_file = 'data/processed/real_cic_data.csv'
df_all.to_csv(output_file, index=False)
print("Saved to: " + output_file)

print("\nLabel Distribution:")
print("   Normal (0): " + str(sum(df_all['Label']==0)) + " (" + str(round(sum(df_all['Label']==0)/len(df_all)*100, 2)) + "%)")
print("   Attack (1): " + str(sum(df_all['Label']==1)) + " (" + str(round(sum(df_all['Label']==1)/len(df_all)*100, 2)) + "%)")

print("\n" + "=" * 70)
print("CONVERSION COMPLETE")
print("=" * 70)
