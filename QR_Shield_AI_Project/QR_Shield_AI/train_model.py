"""Create a reproducible demonstration dataset and train a Random Forest.
The included dataset is synthetic and is for coursework demonstration only.
Replace it with a vetted, licensed real-world dataset before research evaluation.
"""
from pathlib import Path
import random
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
import joblib
from features import extract_features

ROOT = Path(__file__).resolve().parent
random.seed(42)

SAFE_DOMAINS = ["example.com", "wikipedia.org", "python.org", "university.edu",
                "docs.microsoft.com", "www.gov.in", "openai.com"]
BAD_DOMAINS = ["secure-login-check.example", "account-verify.example",
               "payment-wallet-alert.example", "bonus-gift-claim.example",
               "banking-update.example", "signin-confirm.example"]

def make_url(label):
    if label == 0:
        domain = random.choice(SAFE_DOMAINS)
        scheme = random.choice(["https", "https", "http"])
        path = random.choice(["/", "/about", "/help", "/docs", "/news"])
        return f"{scheme}://www.{domain}{path}"
    domain = random.choice(BAD_DOMAINS)
    scheme = random.choice(["http", "https"])
    sub = random.choice(["", "secure.", "verify.account.", "login.user."])
    path = random.choice(["/login", "/verify-account", "/payment/update",
                          "/signin?continue=account", "/claim-bonus"])
    extra = random.choice(["", "?session=839201&redirect=login",
                           "?account=verify&password=update"])
    return f"{scheme}://{sub}{domain}/{path.lstrip('/')}{extra}"

def main():
    rows = []
    for label in (0, 1):
        for _ in range(1200):
            url = make_url(label)
            row = extract_features(url)
            row["label"] = label
            rows.append(row)
    df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)
    (ROOT / "data").mkdir(exist_ok=True)
    df.to_csv(ROOT / "data" / "demo_dataset.csv", index=False)
    X = df.drop(columns=["label"])
    y = df["label"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    model = RandomForestClassifier(
        n_estimators=250, max_depth=12, min_samples_leaf=2,
        class_weight="balanced", random_state=42
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print("DEMONSTRATION DATA ONLY — do not report this as real-world performance.")
    print("Accuracy:", round(accuracy_score(y_test, pred), 4))
    print(classification_report(y_test, pred, target_names=["safe-like", "phishing-like"]))
    print("Confusion matrix:\\n", confusion_matrix(y_test, pred))
    (ROOT / "models").mkdir(exist_ok=True)
    joblib.dump(model, ROOT / "models" / "qr_shield_rf.joblib")
    print("Saved model and data.")

if __name__ == "__main__":
    main()
