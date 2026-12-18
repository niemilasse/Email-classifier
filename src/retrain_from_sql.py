
import sqlite3
import pandas as pd
import joblib

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "emails.db"
CSV_PATH = BASE_DIR / "emails.csv"
MODEL_PATH = BASE_DIR / "email_classifier.joblib"

csv_data = pd.read_csv(CSV_PATH)

csv_data.columns = csv_data.columns.str.strip()

csv_data["title"] = csv_data["title"].fillna("")
csv_data["body"] = csv_data["body"].fillna("")
csv_data["category"] = csv_data["category"].fillna("").str.strip()

connection = sqlite3.connect(DB_PATH)

sql_query = """
SELECT
    title,
    body,
    verified_category AS category
FROM emails
WHERE verified_category IS NOT NULL
  AND verified_category != ''
"""

sql_data = pd.read_sql_query(sql_query, connection)

connection.close()

data = pd.concat([csv_data, sql_data], ignore_index=True)

data["title"] = data["title"].fillna("")
data["body"] = data["body"].fillna("")
data["category"] = data["category"].fillna("").str.strip()

data = data[
    (data["category"] != "") &
    ((data["title"] != "") | (data["body"] != ""))
].copy()

data = data.drop_duplicates(
    subset=["title", "body"],
    keep="last"
)

print("Training examples:", len(data))
print("\nExamples per category:")
print(data["category"].value_counts())

X = data["title"] + " " + data["body"]
y = data["category"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

if y.nunique() < 2:
    raise ValueError("You need at least two different categories to train.")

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

model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("\nModel evaluation:")
print(classification_report(y_test, predictions))

joblib.dump(model, MODEL_PATH)

print("\nNew model trained successfully!")
print("Saved to:", MODEL_PATH)
