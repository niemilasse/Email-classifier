import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from pathlib import Path

data = pd.read_csv(Path(__file__).resolve().parent / "emails.csv")

data.columns = data.columns.str.strip()

data["title"] = data["title"].fillna("")
data["body"] = data["body"].fillna("")
data["category"] = data["category"].fillna("").str.strip()

data = data[
    (data["category"] != "") &
    ((data["title"] != "") | (data["body"] != ""))
].copy()

X = data["title"] + " " + data["body"]
y = data["category"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = Pipeline([
    ("tfidf", TfidfVectorizer(
    analyzer="char_wb",
    ngram_range=(3, 5),
    max_features=30000
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

print("Training model...")
model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("\nModel evaluation:")
print(classification_report(y_test, predictions))

joblib.dump(model, Path(__file__).resolve().parent / "email_classifier.joblib")

print("Model saved successfully!")
