import pandas as pd

# Load your original data
original = pd.read_csv("spam.csv")
print(f"Original data: {len(original)} rows")

# Load the Kaggle dataset
kaggle = pd.read_csv("spam_ham_dataset.csv")
print(f"Kaggle data: {len(kaggle)} rows")

# Check label values
print(f"Label values: {kaggle['label'].unique()}")

# Create result column from 'label' (ham/spam)
kaggle['result'] = kaggle['label']

# Use 'text' column as review
kaggle['review'] = kaggle['text']

# Select only needed columns
kaggle_clean = kaggle[['result', 'review']]

# Combine with original
combined = pd.concat([original, kaggle_clean], ignore_index=True)

# Remove duplicates
combined = combined.drop_duplicates(subset=['review'])

# Save
combined.to_csv("spam_combined.csv", index=False)

print(f"\n✅ Combined dataset saved as 'spam_combined.csv'")
print(f"Total rows: {len(combined)}")
print(f"Spam rows: {len(combined[combined['result']=='spam'])}")
print(f"Ham rows: {len(combined[combined['result']=='ham'])}")