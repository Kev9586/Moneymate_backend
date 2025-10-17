import firebase_admin
from firebase_admin import credentials, firestore, auth
from app.core.config import settings

db = None
firebase_auth = None

def initialize_firebase():
    global db, firebase_auth
    cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
    firebase_admin.initialize_app(cred, {
        'projectId': settings.FIREBASE_PROJECT_ID,
    })
    db = firestore.client()
    firebase_auth = auth