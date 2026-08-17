import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import pickle
import os
import warnings
warnings.filterwarnings('ignore')

print("=" * 70)
print("TRAINING ON REAL CIC-DDoS2019 DATA")
print("=" * 70)

os.makedirs('ml_models/trained', exist_ok=True)

df = pd.read_csv('data/processed/real_cic_data.csv')
print("\nLoaded " + str(len(df)) + " samples with " + str(df.shape[1]) + " features")

feature_cols = [col for col in df.columns if col not in ['AttackType', 'Label']]
X = df[feature_cols].select_dtypes(include=[np.number]).fillna(0)
y = df['Label']

print("\nClass Distribution:")
print("   Normal (0): " + str(sum(y==0)) + " (" + str(round(sum(y==0)/len(y)*100, 2)) + "%)")
print("   Attack (1): " + str(sum(y==1)) + " (" + str(round(sum(y==1)/len(y)*100, 2)) + "%)")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print("\nTraining: " + str(X_train.shape[0]) + " samples")
print("Testing: " + str(X_test.shape[0]) + " samples")

print("\nTraining Random Forest...")
model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
model.fit(X_train_scaled, y_train)

y_pred = model.predict(X_test_scaled)
accuracy = accuracy_score(y_test, y_pred)
print("\nAccuracy: " + str(round(accuracy, 4)))

cm = confusion_matrix(y_test, y_pred)
print("\nConfusion Matrix:")
print("               Predicted")
print("              Normal  Attack")
print("Actual Normal   " + str(cm[0,0]).rjust(5) + "   " + str(cm[0,1]).rjust(5))
print("       Attack   " + str(cm[1,0]).rjust(5) + "   " + str(cm[1,1]).rjust(5))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Normal', 'Attack']))

with open('ml_models/trained/cic_model.pkl', 'wb') as f:
    pickle.dump(model, f)
with open('ml_models/trained/scaler.pkl', 'wb') as f:
    pickle.dump(scaler, f)

print("\nModel saved to: ml_models/trained/cic_model.pkl")
print("Scaler saved to: ml_models/trained/scaler.pkl")
print("=" * 70)
