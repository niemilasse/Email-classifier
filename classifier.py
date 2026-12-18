import joblib
from pathlib import Path

model = joblib.load(Path(__file__).resolve().parent / "email_classifier.joblib")

def classify_email(title, body):

    text = title + " " + body

    probabilities = model.predict_proba([text])[0]

    best_index = probabilities.argmax()

    category = model.classes_[best_index]
    confidence = probabilities[best_index]

    return {
        "category": category,
        "confidence": round(float(confidence), 3)
    }

"""test = classify_email("", "")
print(test["category"])
print(test["confidence"])"""
