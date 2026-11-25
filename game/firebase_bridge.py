

# firebase_bridge.py
# @author Alex
#
# Vad vi har gjort:
# - Skapat en brygga mellan spelet och Firebase.
# - Hämtar spelarens uid och vald level från gameSessions i Firestore.
# - Skickar tillbaka spelresultat (score, stars, success) när banan är klar.
# - Lyssnar i realtid på nya sessioner från webben.
#
# Varför:
# - Spelet ska inte behöva veta hur Firebase fungerar internt.
# - All Firebase-kommunikation samlas här så game.py förblir ren.

import firebase_admin
from firebase_admin import credentials, firestore
from google.cloud.firestore_v1 import FieldFilter
import threading
import time
import os

FIREBASE_TIMEOUT_SECONDS = 3
SERVICE_ACCOUNT_PATH = "codatrail-c6373-firebase-adminsdk-fbsvc-89c62efee8.json"

def _init_firestore():
    if not os.path.exists(SERVICE_ACCOUNT_PATH):
        print("Firebase-nyckel saknas, spelet kör lokalt utan Firebase.")
        return None

    try:
        cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
        if not firebase_admin._apps:
            firebase_admin.initialize_app(cred)
        return firestore.client()
    except Exception as exc:
        print(f"Firebase kunde inte startas, spelet kör lokalt: {exc}")
        return None

# Initierar Firebase med serviceAccountKey om filen finns.
db = _init_firestore()

def _run_with_timeout(action, description):
    result = {}

    def target():
        try:
            result["value"] = action()
        except Exception as exc:
            result["error"] = exc

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(FIREBASE_TIMEOUT_SECONDS)

    if thread.is_alive():
        print(f"{description} tog for lang tid, fortsatter lokalt.") # Nej det gör den inte?
        return None
    if "error" in result:
        print(f"{description} misslyckades: {result['error']}")
        return None
    return result.get("value")

def get_current_session(profile_key):
    """Hämtar aktiv spelsession från Firebase utifrån profileKey.
    Returnerar (uid, session_data) eller (None, None)."""
    if db is None:
        return None, None

    def fetch_sessions():
        return (
            db.collection("gameSessions")
            #.document(uid)
            .where(filter=FieldFilter("status", "==", "pending"))
            .where(filter=FieldFilter("profileKey", "==", profile_key))
            .limit(1)
            .get(timeout=FIREBASE_TIMEOUT_SECONDS)
        )

    sessions = _run_with_timeout(fetch_sessions, "Firebase-session")
    if sessions:
        for doc in sessions:
            return doc.id, doc.to_dict()  # uid, session-data
    
    return None, None

def calculate_stars(state, moves_used, max_moves=50):
    """Räknar ut antal stjärnor baserat på resultat och antal använda kommandon."""
    if state != "won":
        return 0
    if moves_used <= max_moves * 0.4:
        return 3
    elif moves_used <= max_moves * 0.7:
        return 2
    return 1

def send_result(uid, level_id, state, moves_used, score=0, stars=0):
    
    """Skickar spelresultat tillbaka till Firebase när banan är klar."""
    if db is None:
        print("Firebase ej konfigurerat, resultat sparas inte.")
        return

  
    #stars = calculate_stars(state, moves_used)

    result = {
        "levelId": level_id,
        "success": state == "won",
        "stars": stars,
        "score":score,
        "moves used": moves_used,
        "finishedAt": firestore.SERVER_TIMESTAMP
    }

    def write_result():
        db.collection("gameResults").document(uid).set(
            result,
            timeout=FIREBASE_TIMEOUT_SECONDS,
        )

        db.collection("users").document(uid).collection("progress").document(level_id).set({
            "completed": state == "won",
            "stars": stars,
            "bestScore": result["score"],
            "updatedAt": firestore.SERVER_TIMESTAMP
        }, merge=True, timeout=FIREBASE_TIMEOUT_SECONDS)

        db.collection("gameSessions").document(uid).update({
            "status": "finished"
        }, timeout=FIREBASE_TIMEOUT_SECONDS)

        print(f"Resultat skickat: {result}")

    _run_with_timeout(write_result, "Firebase-resultat")


def get_robot_color(uid):
    if db is None:
        return "orange"
    def fetch():
        doc = db.collection("users").document(uid).get(timeout=FIREBASE_TIMEOUT_SECONDS)
        if doc.exists:
            return doc.to_dict().get("robotColor", "orange")
        return "orange"
    return _run_with_timeout(fetch, "Firebase-robotfärg") or "orange"
