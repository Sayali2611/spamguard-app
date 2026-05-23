from flask import Flask, request, render_template, jsonify, session, redirect, url_for
import spacy
from pickle import load
import os
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
import base64
import re

load_dotenv()
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "your-secret-key-change-this")

app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_USE_SIGNER'] = True
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://localhost:5000/oauth2callback")

# Load ML model
with open("model.pkl", "rb") as f:
    model = load(f)
with open("vector.pkl", "rb") as f:
    tv = load(f)

nlp = spacy.load("en_core_web_sm")


def clean_function(text):
    text = str(text).lower()
    doc = nlp(text)
    tokens = [t.lemma_ for t in doc if not t.is_punct and not t.is_stop and not t.is_space]
    return " ".join(tokens)


def predict(text):
    clean = clean_function(text)
    vec = tv.transform([clean])
    result = model.predict(vec)[0]
    proba = model.predict_proba(vec)[0].max()
    confidence = round(proba * 100, 2)
    display_result = "Spam" if result.lower() == "spam" else "Not Spam"
    return display_result, confidence


def extract_email_body(payload):
    """Recursively extract email body from Gmail API response"""
    body = ""

    # Check if this part has body data
    if 'body' in payload and 'data' in payload['body']:
        try:
            body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8', errors='ignore')
            if body.strip():
                return body
        except:
            pass

    # Check for parts (multipart emails)
    if 'parts' in payload:
        for part in payload['parts']:
            # Prefer text/plain over text/html
            if part['mimeType'] == 'text/plain':
                if 'data' in part.get('body', {}):
                    try:
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='ignore')
                        if body.strip():
                            return body
                    except:
                        pass
            elif part['mimeType'] == 'text/html' and not body:
                if 'data' in part.get('body', {}):
                    try:
                        # Extract HTML but keep as fallback
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='ignore')
                        # Remove HTML tags for cleaner text
                        body = re.sub(r'<[^>]+>', ' ', body)
                        body = re.sub(r'\s+', ' ', body).strip()
                    except:
                        pass
            # Recursively check nested parts
            elif 'parts' in part:
                nested_body = extract_email_body(part)
                if nested_body:
                    return nested_body

    return body


@app.route("/")
def home():
    is_authenticated = 'credentials' in session
    return render_template("home.html", authenticated=is_authenticated)


@app.route("/predict", methods=["POST"])
def predict_api():
    data = request.get_json()
    text = data.get("text", "")
    if not text or len(text.strip()) < 5:
        return jsonify({"error": "Please enter at least 5 characters"}), 400
    label, confidence = predict(text)
    return jsonify({"result": label, "confidence": confidence})


@app.route("/check-recent")
def check_recent():
    if 'credentials' not in session:
        return jsonify({"error": "Please connect your Gmail first"}), 401

    try:
        creds_info = session['credentials']
        creds = Credentials(
            token=creds_info.get('token'),
            refresh_token=creds_info.get('refresh_token'),
            token_uri=creds_info.get('token_uri'),
            client_id=creds_info.get('client_id'),
            client_secret=creds_info.get('client_secret'),
            scopes=creds_info.get('scopes')
        )
        service = build('gmail', 'v1', credentials=creds)

        # Get latest email
        results = service.users().messages().list(userId='me', maxResults=1).execute()
        messages = results.get('messages', [])

        if not messages:
            return jsonify({"error": "No emails found"}), 404

        msg = service.users().messages().get(userId='me', id=messages[0]['id'], format='full').execute()

        # IMPROVED BODY EXTRACTION
        body = extract_email_body(msg['payload'])

        # Get email subject for context
        subject = ""
        headers = msg['payload'].get('headers', [])
        for header in headers:
            if header['name'].lower() == 'subject':
                subject = header['value']
                break

        if not body or len(body.strip()) < 10:
            return jsonify({"error": "Could not extract email body (email might be empty or only images)"}), 500

        label, confidence = predict(body)
        return jsonify({
            "result": label,
            "confidence": confidence,
            "body": f"📧 Subject: {subject}\n\n{body[:500]}" + ("..." if len(body) > 500 else "")
        })

    except Exception as e:
        print(f"Error in check-recent: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route("/login")
def login():
    if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
        return "Google OAuth not configured", 500

    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [REDIRECT_URI],
            }
        },
        scopes=["https://www.googleapis.com/auth/gmail.readonly"],
        redirect_uri=REDIRECT_URI,
    )
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent'
    )
    session['state'] = state
    session.modified = True
    return redirect(authorization_url)


@app.route("/oauth2callback")
def oauth2callback():
    url_state = request.args.get('state')
    session_state = session.get('state')

    if not url_state or not session_state or url_state != session_state:
        return "State mismatch! Please try again.", 400

    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [REDIRECT_URI],
            }
        },
        scopes=["https://www.googleapis.com/auth/gmail.readonly"],
        state=session_state,
        redirect_uri=REDIRECT_URI,
    )

    flow.fetch_token(authorization_response=request.url)
    credentials = flow.credentials

    session['credentials'] = {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes
    }

    session.modified = True
    return redirect(url_for('home'))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('home'))


@app.route("/debug-routes")
def debug_routes():
    return str([rule.rule for rule in app.url_map.iter_rules()])

if __name__ == "__main__":
    app.run(debug=True)