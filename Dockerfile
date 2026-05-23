FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for spaCy
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download the spaCy model correctly (this will NOT use the broken URL)
RUN python -m spacy download en_core_web_sm

# Copy the rest of the application
COPY . .

# Run the application
CMD ["gunicorn", "--bind", "0.0.0.0:10000", "app:app"]