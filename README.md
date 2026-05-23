🛡️ SpamGuard AI

> AI-powered email spam detection system with real-time Gmail monitoring.

[![Live Demo](https://img.shields.io/badge/Live-Demo-purple?style=for-the-badge)](https://spamguard-app-v807.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3.3-black?style=for-the-badge)](https://flask.palletsprojects.com)

---

## 📌 About

SpamGuard AI uses **Machine Learning** (Logistic Regression + TF-IDF) to classify emails as Spam or Ham with confidence scoring.

**Features:**
- 📝 Manual email paste & analyze
- 🔐 Gmail OAuth integration  
- 📬 Fetch & scan latest email
- ⚡ Live inbox monitoring (10s intervals)
- 📊 Confidence score display
- 🎨 Modern glassmorphism UI

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, Flask |
| ML | scikit-learn, pandas, numpy |
| NLP | spaCy |
| API | Google Gmail API |
| Frontend | HTML5, CSS3, JS |
| Deployment | Render (Docker + Gunicorn) |

---

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/Sayali2611/spamguard-app.git
cd spamguard-app

# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Run
python app.py
Visit http://localhost:5000

🔐 Environment Variables
env
SECRET_KEY=your-secret-key
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
REDIRECT_URI=http://localhost:5000/oauth2callback
📁 Project Structure
text
spamguard-app/
├── app.py              # Flask application
├── requirements.txt    # Dependencies
├── Dockerfile         # Container config
├── model.pkl          # Trained model
├── vector.pkl         # TF-IDF vectorizer
└── templates/
    └── home.html      # Frontend
🔗 Links
Live Demo: spamguard-app-v807.onrender.com

GitHub: github.com/Sayali2611/spamguard-app

📄 License
MIT © Sayali

Built with Python 🐍 | Deployed on Render ☁️

---

## **Copy-Paste Ready:**

This is **clean, professional, and concise** - perfect for your GitHub repo! 🚀
