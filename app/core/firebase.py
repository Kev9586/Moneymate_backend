import firebase_admin
from firebase_admin import credentials, firestore, auth
from app.core.config import settings
from google.auth import credentials as google_credentials

db = None
firebase_auth = None

def initialize_firebase():
    global db, firebase_auth

    # Unconditional emulator setup for test environment
    if settings.APP_ENV == 'test':
        if not firebase_admin._apps:
            cred = google_credentials.AnonymousCredentials()
            firebase_admin.initialize_app(cred, {'projectId': settings.FIREBASE_PROJECT_ID})
        db = firestore.client()
        firebase_auth = auth
        return

    # Production initialization
    if not firebase_admin._apps:
        cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
        firebase_admin.initialize_app(cred)
    
    db = firestore.client()
    firebase_auth = auth

def get_db():
    return db

def get_auth():
    return firebase_auth