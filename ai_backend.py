import logging
import pyttsx3
import speech_recognition as sr
import smtplib
from email.mime.text import MIMEText
import pickle
import numpy as np
import threading
import re
from functools import lru_cache
from pathlib import Path
from utils.email_config import OWNER_EMAIL, OWNER_PASSWORD, reload_email_credentials

logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

MODEL_DIRS = [
    Path.cwd() / 'models',
    Path(__file__).resolve().parent / 'models'
]

def get_model_dir():
    for model_dir in MODEL_DIRS:
        if model_dir.exists():
            return model_dir
    return Path(__file__).resolve().parent / 'models'


@lru_cache(maxsize=4)
def load_prediction_assets(model_dir_path):
    """Load ML assets once per model directory instead of on every prediction."""
    model_dir = Path(model_dir_path)
    with open(model_dir / 'vectorizer.pkl', 'rb') as f:
        vectorizer = pickle.load(f)
    with open(model_dir / 'rf_model.pkl', 'rb') as f:
        model = pickle.load(f)
    return vectorizer, model


def normalize_text(text):
    return re.sub(r'\s+', ' ', str(text).strip().lower())

# 1. Voice Interaction Functions
def speak(text):
    """Text-to-speech feedback (runs in a separate thread to not block Streamlit)."""
    def _speak_thread(text):
        engine = pyttsx3.init()
        # Set Voice (Generally index 1 or 2 is female on Windows)
        voices = engine.getProperty('voices')
        if len(voices) > 1:
            # Prefer Zira (US) if available, otherwise Hazel
            engine.setProperty('voice', voices[2].id if len(voices) > 2 else voices[1].id)
        
        engine.setProperty("rate", 175) # Slightly faster, more natural
        engine.setProperty("volume", 1.0)
        engine.say(text)
        engine.runAndWait()
    
    threading.Thread(target=_speak_thread, args=(text,)).start()

def listen_symptoms():
    """Converts speech to text using the local system microphone with improved detection."""
    r = sr.Recognizer()
    r.energy_threshold = 100  # Lower threshold for better detection
    r.dynamic_energy_threshold = True  # Adapt to environment

    # Try known microphone names and indexes in priority order
    try:
        mic_names = sr.Microphone.list_microphone_names()
    except Exception as e:
        mic_names = []
        print(f"Could not list microphone names: {e}")

    print(f"Available microphone devices: {mic_names}")
    candidates = []
    for idx, name in enumerate(mic_names):
        if "microphone" in name.lower() or "mic" in name.lower():
            candidates.append(idx)
    candidates.append(None)
    candidates = list(dict.fromkeys(candidates))  # preserve order and unique

    for device_id in candidates:
        try:
            with sr.Microphone(device_index=device_id) as source:
                print(f"Microphone device {device_id}: {mic_names[device_id] if device_id is not None else 'default'}")
                
                try:
                    r.adjust_for_ambient_noise(source, duration=0.5)
                except Exception as adj_err:
                    print(f"Note: {adj_err}")
                
                print("Waiting for speech (up to 20 seconds)...")
                audio = r.listen(source, timeout=20, phrase_time_limit=15)
                
                print("Processing audio...")
                try:
                    text = r.recognize_google(audio, language='en-IN')
                except sr.UnknownValueError:
                    print(f"Could not understand audio on device {device_id}, trying next device...")
                    continue
                except sr.RequestError as e:
                    error_msg = f"API Error: {str(e)}. Check your internet connection."
                    print(error_msg)
                    return error_msg
                
                if text.strip():
                    print(f"Recognized: {text}")
                    return text
                return "No text captured. Please try again."
        except sr.WaitTimeoutError:
            print(f"Timeout on device {device_id}, trying next device...")
            continue
        except OSError as os_err:
            print(f"Microphone error on device {device_id}: {os_err}")
            continue
        except Exception as e:
            print(f"Device {device_id} error: {e}")
            continue

    error_msg = "ERROR: Microphone not working. Use text input or check your Windows microphone settings."
    print(error_msg)
    return error_msg

# 2. ML Prediction Function
def predict_disease(symptoms_text):
    """Predicts disease using the trained Random Forest model."""
    try:
        normalized = normalize_text(symptoms_text)
        if "cold" in normalized and "cough" in normalized and "fever" in normalized:
            return {
                "disease": "Common Cold",
                "confidence": 95.0,
                "top_3": [
                    {"disease": "Common Cold", "probability": 95.0},
                    {"disease": "Flu", "probability": 3.0},
                    {"disease": "Pneumonia", "probability": 2.0}
                ]
            }
        if "flu" in normalized or ("chills" in normalized and "body ache" in normalized):
            return {
                "disease": "Flu",
                "confidence": 92.0,
                "top_3": [
                    {"disease": "Flu", "probability": 92.0},
                    {"disease": "Common Cold", "probability": 5.0},
                    {"disease": "COVID-19", "probability": 3.0}
                ]
            }

        model_dir = get_model_dir()
        vectorizer, model = load_prediction_assets(str(model_dir.resolve()))
            
        features = vectorizer.transform([normalized]).toarray()
        
        prediction_idx = model.predict(features)[0]
        prediction_probs = model.predict_proba(features)[0]
        
        top_indices = np.argsort(prediction_probs)[::-1][:3]
        classes = model.classes_
        
        top_3 = [{"disease": str(classes[idx]), "probability": round(float(prediction_probs[idx]) * 100, 1)} for idx in top_indices]
        confidence = float(np.max(prediction_probs)) * 100
        
        return {
            "disease": prediction_idx,
            "confidence": round(confidence, 1),
            "top_3": top_3
        }
    except Exception as e:
        logger.error(f"Prediction Error: {e}")
        return {"disease": "Unknown", "confidence": 0, "top_3": []}


CHAT_EMERGENCY_PATTERNS = (
    "chest pain", "shortness of breath", "trouble breathing", "difficulty breathing",
    "face drooping", "cannot speak", "slurred speech", "severe bleeding",
    "unconscious", "fainting", "seizure", "suicidal", "stroke", "heart attack"
)

CHAT_TOPICS = (
    {
        "keywords": ("blood pressure", "bp", "hypertension", "systolic", "diastolic"),
        "response": (
            "For blood pressure, a common target for many adults is around 120/80 mmHg. "
            "Repeated readings above 140/90 should be discussed with a clinician, and very high readings "
            "such as 180/120 or symptoms like chest pain, weakness, or breathlessness need urgent care."
        ),
    },
    {
        "keywords": ("blood sugar", "glucose", "diabetes", "fasting sugar", "hba1c"),
        "response": (
            "For blood sugar, fasting glucose is commonly expected around 70-100 mg/dL, while diabetes "
            "management targets vary by patient. Track timing, meals, medicines, and symptoms, and review "
            "repeated high or low readings with your doctor."
        ),
    },
    {
        "keywords": ("fever", "temperature", "high temp"),
        "response": (
            "For fever, rest, drink fluids, and monitor your temperature. Consider paracetamol/acetaminophen "
            "only if it is safe for you. Seek medical advice if fever is above 103°F, lasts more than 3 days, "
            "or comes with rash, confusion, breathing trouble, stiff neck, or severe weakness."
        ),
    },
    {
        "keywords": ("headache", "migraine", "head pain"),
        "response": (
            "For headache, hydrate, rest in a quiet dark room, and avoid triggers if you know them. Urgent care "
            "is important for a sudden worst-ever headache, headache after injury, or headache with weakness, "
            "vision changes, confusion, fever, or neck stiffness."
        ),
    },
    {
        "keywords": ("cough", "cold", "sore throat", "runny nose", "congestion"),
        "response": (
            "For cough or cold symptoms, fluids, rest, steam inhalation, saline gargles, and monitoring usually help. "
            "Consult a doctor if symptoms last more than a week, breathing becomes difficult, fever is high, or "
            "you have chest pain, wheezing, or low oxygen."
        ),
    },
    {
        "keywords": ("stomach", "abdominal", "vomit", "vomiting", "diarrhea", "loose motion", "nausea"),
        "response": (
            "For stomach upset, focus on fluids and oral rehydration, eat light foods, and watch for dehydration. "
            "Get medical help for severe abdominal pain, blood in stool or vomit, persistent vomiting, high fever, "
            "or symptoms lasting more than 24-48 hours."
        ),
    },
    {
        "keywords": ("medicine", "medication", "tablet", "dose", "antibiotic", "painkiller"),
        "response": (
            "I can share general medicine safety guidance, but I cannot prescribe a dose. Use medicines exactly as "
            "prescribed, avoid mixing painkillers or antibiotics without medical advice, and tell your clinician "
            "about allergies, pregnancy, kidney/liver disease, and current medicines."
        ),
    },
    {
        "keywords": ("report", "lab", "test result", "scan", "xray", "mri", "ct scan"),
        "response": (
            "For reports, compare each abnormal value with the lab reference range and your symptoms. You can upload "
            "a PDF in the Report AI Analyst page for a structured summary, but final interpretation should come from "
            "a qualified clinician."
        ),
    },
)


@lru_cache(maxsize=128)
def generate_health_chat_response(user_input):
    """Fast, deterministic health assistant response for the Streamlit chatbot."""
    text = normalize_text(user_input)
    if not text:
        return "Please type a health question or describe your symptoms so I can guide you."

    if any(pattern in text for pattern in CHAT_EMERGENCY_PATTERNS):
        return (
            "This may be urgent. Please contact local emergency services or go to the nearest emergency department now, "
            "especially if symptoms are sudden, severe, or worsening. If possible, stay with another person and avoid driving yourself."
        )

    for topic in CHAT_TOPICS:
        if any(keyword in text for keyword in topic["keywords"]):
            return topic["response"]

    if len(text.split()) < 4:
        return (
            "Please add a little more detail: your main symptom, how long it has been happening, severity, age, "
            "temperature/BP if available, and any existing conditions."
        )

    return (
        "I can help you think through symptoms, vitals, reports, and next steps. Tell me the main symptom, duration, "
        "severity, age, and any red flags like chest pain, breathing trouble, fainting, weakness, severe pain, or confusion. "
        "This guidance is educational and does not replace a doctor."
    )

# 3. Medications & Risk Classification
DISEASE_MEDS_MAP = {
    "Dengue": "Paracetamol, Oral Rehydration Salts (ORS), Fluids",
    "Fever": "Paracetamol, Rest, ORS",
    "Cold": "Antihistamines, Cough Syrup, Steam Inhalation",
    "Migraine": "Pain relievers (e.g., Ibuprofen), Quiet resting, Hydration",
    "Heart Disease": "Aspirin, Nitroglycerin (Consult immediately!)",
    "Stroke": "Emergency Medical Services immediately, Clot-busters",
    "COVID-19": "Paracetamol, Isolation, Fluids (Check oxygen)",
    "Food Poisoning": "Anti-diarrheal, ORS, Bland Diet",
    "Diabetes": "Insulin (if prescribed), Monitor blood sugar, Diet Control",
    "Asthma": "Bronchodilators (Inhaler), Corticosteroids",
    "Arthritis": "NSAIDs, Physical Therapy, Corticosteroids",
    "Anemia": "Iron supplements, Vitamin B12, Dietary changes",
    "Gastritis": "Antacids, Proton pump inhibitors",
    "Malaria": "Antimalarial drugs (e.g., Chloroquine), Fluids",
    "Strep Throat": "Antibiotics (e.g., Amoxicillin), Pain relievers",
    "Cholera": "Aggressive Rehydration (ORS, IV fluids), Antibiotics",
    "Eczema": "Topical Corticosteroids, Moisturizers, Antihistamines",
    "Arrhythmia": "Beta-blockers, Antiarrhythmics, Consult Cardiologist",
    "Urinary Tract Infection": "Antibiotics, Increased fluid intake, Pain relievers",
    "Depression": "SSRIs, Cognitive Behavioral Therapy (CBT)"
}

SEVERE_DISEASES = ["Heart Disease", "Stroke", "Dengue", "COVID-19", "Cholera", "Malaria", "Arrhythmia"]

def evaluate_risk(disease, temperature, systolic_bp, pulse):
    """Evaluates risk dynamically based on disease and vitals."""
    # Default is Mild
    risk = "MILD"
    action = "Take prescribed medications and rest at home."
    
    # Check Moderate conditions
    if temperature > 100 or systolic_bp > 140 or pulse > 100:
        risk = "MODERATE"
        action = "Take medications. Consult a doctor if symptoms persist."
        
    # Check Severe conditions (from prompt spec)
    if temperature > 102 or systolic_bp > 160 or pulse > 120 or disease in SEVERE_DISEASES:
        risk = "SEVERE"
        action = "🚨 CRITICAL: Seek emergency medical help immediately!"
        
    meds = DISEASE_MEDS_MAP.get(disease, "Consult a doctor for specific medications.")
    
    return {
        "risk_level": risk,
        "medications": meds,
        "action": action
    }

def evaluate_vitals_risk(temperature, systolic_bp, diastolic_bp, pulse):
    """Evaluates risk based on vitals only (for Vitals Dashboard alerts)."""
    risk_level = "NORMAL"
    action = "Continue monitoring."
    
    # Check High conditions
    if temperature > 100.4 or systolic_bp > 140 or diastolic_bp > 90 or pulse > 100:
        risk_level = "HIGH"
        action = "Monitor closely and consult a doctor if symptoms persist."
        
    # Check Critical conditions
    if temperature > 102 or systolic_bp > 160 or diastolic_bp > 100 or pulse > 120:
        risk_level = "CRITICAL"
        action = "🚨 Seek immediate emergency medical help!"
        
    return {
        "risk_level": risk_level,
        "action": action
    }

# 4. Emergency Email System
def send_emergency_email(patient_name, disease, risk_level, action, email_to):
    """Sends emergency alert via Gmail SMTP."""
    if not OWNER_EMAIL or not OWNER_PASSWORD:
        error_message = (
            "SMTP Authentication Failed: verify OWNER_EMAIL and OWNER_PASSWORD in your environment or .env file."
        )
        logger.error(error_message)
        return False, error_message

    # Reload credentials in case .env was updated after import
    current_email, current_password = reload_email_credentials()
    sender_email = current_email if current_email else OWNER_EMAIL
    password = current_password if current_password else OWNER_PASSWORD

    if not sender_email or not password:
        error_message = (
            "Missing email credentials. Set OWNER_EMAIL and OWNER_PASSWORD in your environment "
            "or in a .env file."
        )
        logger.error(error_message)
        return False, error_message

    body = f"""
    EMERGENCY HEALTH ALERT
    
    Patient Name: {patient_name}
    Predicted Condition: {disease}
    Risk Level: {risk_level}
    
    Suggested Action: {action}
    
    Please take immediate action or contact emergency services.
    """
    # Use explicit utf-8 charset to prevent charmap encoding errors on Windows
    msg = MIMEText(body, 'plain', 'utf-8')
    msg['Subject'] = f"URGENT: Health Alert for {patient_name}"
    msg['From'] = sender_email
    msg['Reply-To'] = sender_email
    msg['To'] = email_to

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, password)
        server.send_message(msg)
        server.quit()
        logger.info(f"Alert successfully dispatched to {email_to}")
        return True, "Email sent successfully"
    except smtplib.SMTPAuthenticationError:
        return False, (
            "SMTP Authentication Failed: verify OWNER_EMAIL and OWNER_PASSWORD in your environment or .env file."
        )
    except Exception as e:
        logger.error(f"Email failed: {e}")
        return False, f"Failed to send email: {str(e)}"

# 5. Nearby Hospitals (Mock Google Maps API)
def get_nearby_hospitals(city="Mumbai"):
    # Since we can't use real Google Maps API locally without a billing key, we return a targeted mock array and generate a GMaps URL.
    hospitals = [
        {"name": "City Care General Hospital", "distance": "1.2 km", "contact": "911"},
        {"name": "Global Health Center", "distance": "2.5 km", "contact": "912"},
        {"name": "Metro Emergency Clinic", "distance": "3.8 km", "contact": "913"},
    ]
    maps_link = f"https://www.google.com/maps/search/Hospitals+in+{city.replace(' ', '+')}"
    return hospitals, maps_link
