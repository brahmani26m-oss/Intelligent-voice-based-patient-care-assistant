import json
import math
import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report
import pickle

DATASET_PATHS = [
    os.path.join('data', 'improved_disease_symptoms.csv'),
    os.path.join('data', 'disease_symptoms.csv'),
    os.path.join('data', 'symptoms_diseases.csv'),
    os.path.join('data', 'kaggle_symptom_disease.csv')
]


def load_training_dataset():
    """Attempt to load a local Kaggle-style symptoms dataset from disk."""
    for path in DATASET_PATHS:
        if os.path.exists(path):
            try:
                df = pd.read_csv(path)
                if {'Symptoms', 'Disease'}.issubset(df.columns):
                    return df[['Symptoms', 'Disease']].dropna().reset_index(drop=True), path
                if df.shape[1] >= 2:
                    return df.iloc[:, [0, 1]].rename(columns={df.columns[0]: 'Symptoms', df.columns[1]: 'Disease'}).dropna().reset_index(drop=True), path
            except Exception as exc:
                print(f"Failed to load dataset from {path}: {exc}")
    return None, None


def create_and_train_model():
    print("Searching for a local Kaggle dataset...")
    df, dataset_path = load_training_dataset()
    if df is not None:
        print(f"Loaded training data from {dataset_path}.")
        counts = df['Disease'].value_counts()
        if counts.min() < 5:
            print("Augmenting local dataset so each disease has at least 5 examples...")
            augmented_rows = []
            for _, row in df.iterrows():
                disease_count = counts[row['Disease']]
                repeat = math.ceil(5 / disease_count)
                augmented_rows.extend([row] * repeat)
            df = pd.DataFrame(augmented_rows, columns=['Symptoms', 'Disease'])
    else:
        print("No local Kaggle dataset found. Generating synthetic disease-symptom dataset (expanded)...")
        data = [
            ("fever headache body ache shivering chills", "Fever"),
            ("high fever severe headache vomiting joint pain rash back pain muscle ache", "Dengue"),
            ("cough runny nose sore throat sneezing congestion", "Cold"),
            ("severe headache nausea sensitivity to light vomiting throbbing pain", "Migraine"),
            ("chest pain shortness of breath sweating arm pain jaw pain", "Heart Disease"),
            ("sudden numbness confusion trouble speaking balance loss vision loss", "Stroke"),
            ("fever dry cough loss of smell loss of taste breathing difficulty", "COVID-19"),
            ("stomach pain nausea vomiting diarrhea cramps", "Food Poisoning"),
            ("frequent urination excessive thirst fatigue weight loss blurry vision", "Diabetes"),
            ("wheezing shortness of breath chest tightness coughing", "Asthma"),
            ("joint pain stiffness swelling redness decreased range of motion", "Arthritis"),
            ("fatigue weakness pale skin cold hands dizziness shortness of breath", "Anemia"),
            ("stomach ache heartburn bloating burping nausea", "Gastritis"),
            ("fever chills sweats fatigue headache muscle ache", "Malaria"),
            ("sore throat difficulty swallowing swollen glands fever", "Strep Throat"),
            ("diarrhea fever stomach cramps nausea vomiting", "Cholera"),
            ("itching redness rash dry skin peeling", "Eczema"),
            ("chest pain rapid heartbeat dizziness shortness of breath fainting", "Arrhythmia"),
            ("painful urination frequent urination blood in urine lower back pain", "Urinary Tract Infection"),
            ("feeling sad hopeless fatigue loss of interest trouble sleeping", "Depression")
        ]

        expanded_data = []
        for symptoms, disease in data:
            for _ in range(60):
                symptom_list = symptoms.split()
                if len(symptom_list) > 1:
                    drop_idx = np.random.randint(0, len(symptom_list))
                    var_symptoms = " ".join([s for i, s in enumerate(symptom_list) if i != drop_idx])
                else:
                    var_symptoms = symptoms
                expanded_data.append((var_symptoms, disease))
                expanded_data.append((symptoms, disease))

        df = pd.DataFrame(expanded_data, columns=['Symptoms', 'Disease'])

    print("Vectorizing symptoms with TF-IDF...")
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
    X = vectorizer.fit_transform(df['Symptoms'])
    y = df['Disease']

    print("Splitting dataset for validation...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print("Training Random Forest Classifier...")
    model = RandomForestClassifier(n_estimators=200, max_depth=15, random_state=42)
    model.fit(X_train, y_train)

    print("Evaluating performance on validation set...")
    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    report = classification_report(y_test, predictions, output_dict=True)
    cv_folds = min(5, y_train.value_counts().min())
    if cv_folds < 2:
        cv_folds = 2
    print(f"Using {cv_folds}-fold cross-validation for model validation...")
    cv_scores = cross_val_score(model, X_train, y_train, cv=cv_folds, scoring='accuracy')

    metrics = {
        'accuracy': float(accuracy),
        'cv_mean_accuracy': float(np.mean(cv_scores)),
        'cv_std_accuracy': float(np.std(cv_scores)),
        'classification_report': report
    }

    output_dir = os.path.join('models')
    os.makedirs(output_dir, exist_ok=True)

    with open(os.path.join(output_dir, 'rf_model.pkl'), 'wb') as f:
        pickle.dump(model, f)
    with open(os.path.join(output_dir, 'vectorizer.pkl'), 'wb') as f:
        pickle.dump(vectorizer, f)

    with open(os.path.join(output_dir, 'metrics.json'), 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2, default=float)

    print(f"Training complete. Validation accuracy: {accuracy:.3f}")
    print(f"Cross-validation mean accuracy: {np.mean(cv_scores):.3f}")
    print("Saved model, vectorizer, and metrics to the models/ folder.")

    return metrics


if __name__ == '__main__':
    create_and_train_model()
