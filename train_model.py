import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from pickle import dump
import re

# Load the combined dataset
data = pd.read_csv("spam_combined.csv")

def clean_function(text):
    text = str(text).lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

print("🔄 Cleaning reviews...")
data["clean_review"] = data["review"].apply(clean_function)

print("📊 Vectorizing...")
tv = TfidfVectorizer(max_features=10000, ngram_range=(1, 2))
vector = tv.fit_transform(data["clean_review"])

print("🎯 Training Logistic Regression...")
model = LogisticRegression(max_iter=1000)
model.fit(vector, data["result"])

print("💾 Saving model...")
with open("model.pkl", "wb") as f:
    dump(model, f)
with open("vector.pkl", "wb") as f:
    dump(tv, f)

print(f"✅ Model trained successfully!")
print(f"Total: {len(data)} rows")
print(f"Spam: {len(data[data['result']=='spam'])}")
print(f"Ham: {len(data[data['result']=='ham'])}")