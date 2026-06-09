import spacy

# Load spaCy model (English)
try:
    nlp = spacy.load("en_core_web_sm")
except:
    import os
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# Define common symptoms mapped to feature indices
SYMPTOM_MAP = {
    "fever": 0,
    "temperature": 0,
    "cough": 1,
    "fatigue": 2,
    "tired": 2,
    "difficulty breathing": 3,
    "shortness of breath": 3,
    "breathless": 3
}

def extract_symptoms(text):
    """
    Extracts symptoms from text and returns a feature vector.
    """
    doc = nlp(text.lower())
    features = [0] * 4 # Matching the 4 features in train_models.py
    
    extracted = []
    for symptom, index in SYMPTOM_MAP.items():
        if symptom in doc.text:
            features[index] = 1
            extracted.append(symptom)
            
    return features, extracted
