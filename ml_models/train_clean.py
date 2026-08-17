#!/usr/bin/env python3
"""
Clean training script for SDN controller (6 features)
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

print("="*60)
print("TRAINING 6-FEATURE MODEL FOR SDN CONTROLLER")
print("="*60)

os.makedirs('trained', exist_ok=True)

# Load data
df = pd.read_csv('data/processed/real_cic_data.csv')
print(f"Loaded {len(df)} samples")

# Use exactly 6 features
feature_cols = [
    'Flow Duration',
    'Total Fwd Packets',
    'Total Backward Packets',
    'Flow Bytes/s',
    'Flow Packets/s',
    'Average Packet Size'
]

# Check available features
available = [c for c in feature_cols if c in df.columns]
print(f"Using features: {available}")

X = df[available].fillna(0)
y = df['Label']

# Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3)

# Scale
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)

# Train
model = RandomForestClassifier(n_estimators=100)
model.fit(X_train, y_train)

# Test
X_test = scaler.transform(X_test)
acc = model.score(X_test, y_test)
print(f"Accuracy: {acc:.4f}")

# Save
with open('trained/simple_model.pkl', 'wb') as f:
    pickle.dump(model, f)
with open('trained/simple_scaler.pkl', 'wb') as f:
    pickle.dump(scaler, f)

print("✅ Model saved to trained/simple_model.pkl")
