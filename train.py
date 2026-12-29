import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

df = pd.read_csv("phishing_features.csv")

# Exclude has_https because label 0 in this CSV has 0% HTTPS (bare domains only)
FEATURES = [
    "url_length",
    "num_dots",
    "has_ip",
    "num_subdirs",
    "num_params",
    "suspicious_words",
    "special_char_count",
    "digits_count",
]

# Balance the dataset 50/50
legit_df = df[df["label"] == 0]
phish_df = df[df["label"] == 1].sample(n=len(legit_df), random_state=42)
balanced_df = pd.concat([legit_df, phish_df]).sample(frac=1, random_state=42)

X = balanced_df[FEATURES].fillna(0)
y = balanced_df["label"]

print("Balanced class counts:\n", y.value_counts())

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = RandomForestClassifier(
    n_estimators=200, max_depth=8, random_state=42, n_jobs=-1
)
model.fit(X_train, y_train)

preds = model.predict(X_test)
print("Accuracy:", round(accuracy_score(y_test, preds), 4))
print(classification_report(y_test, preds, target_names=["Legitimate", "Phishing"]))

joblib.dump({"model": model, "features": FEATURES}, "phishing-model.joblib")
print("Saved fixed phishing-model.joblib")
