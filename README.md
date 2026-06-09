# AI Patient Care Assistant 🏥

A professional-grade AI healthcare web application built with Streamlit, Scikit-Learn, and spaCy.

## 🚀 Features

- **Premium UI**: Glassmorphism design, smooth animations, and responsive layout.
- **Patient Registration**: Securely store patient data and caregiver information (SQLite).
- **AI Health Checkup**: Voice-to-Text (Google STT) and NLP (spaCy) to extract symptoms and predict diseases.
- **Vitals Tracking**: Interactive dashboard for temperature, pulse, and BP monitoring.
- **Medical Report AI**: Extract text from PDF reports and get AI-powered severity analysis.
- **Voice Guided**: Integrated microphone support with text-input fallback.

## 🛠️ Tech Stack

- **Application**: [Streamlit](https://streamlit.io/)
- **Machine Learning**: Scikit-Learn (Random Forest)
- **Natural Language Processing**: spaCy
- **OCR/PDF**: PyMuPDF (Fitz)
- **Speech**: SpeechRecognition & streamlit-mic-recorder
- **Database**: SQLite

## 📦 Installation & Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Create a `.env` file**:
   ```bash
   cp .env.example .env
   ```
   On Windows PowerShell, use:
   ```powershell
   copy .env.example .env
   ```
   Then update `.env` with your Gmail credentials:
   ```text
   OWNER_EMAIL=your-email@gmail.com
   OWNER_PASSWORD=your-app-password
   ```

3. **Train AI Models and generate validation metrics**:
   ```bash
   python train_models.py
   ```
   Training now includes a train/test split, cross-validation, and saves `models/metrics.json`.
   - Optional: place a Kaggle dataset CSV into `data/` named `disease_symptoms.csv`, `symptoms_diseases.csv`, or `kaggle_symptom_disease.csv`.
   - The file should contain `Symptoms` and `Disease` columns (or the first two columns will be used).

4. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

## 📂 Project Structure

```text
├── assets/
│   └── styles.css            # Custom premium CSS
├── utils/
│   ├── audio_proc.py         # STT utilities
│   ├── nlp_symptoms.py       # NLP symptom extraction
│   └── pdf_analyzer.py       # PDF processing
├── models/
│   ├── rf_model.pkl          # Trained Random Forest model
│   ├── vectorizer.pkl        # TF-IDF vectorizer
│   └── metrics.json          # Training validation metrics
├── app.py                    # Main application entry
├── database.py               # SQLite database logic
├── train_models.py           # ML training script
├── requirements.txt
├── .env.example              # Sample environment variables for secrets
├── .gitignore                # Local ignore rules for environment and cache
├── tests/                    # Unit tests
└── README.md
```

## ⚠️ Disclaimer
This application is for educational and demonstrational purposes only. The AI predictions are not a substitute for professional medical advice, diagnosis, or treatment.
