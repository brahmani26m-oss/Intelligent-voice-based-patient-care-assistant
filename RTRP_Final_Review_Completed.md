# RTRP Final Review - AI Patient Care Assistant

## GOKARAJU RANGARAJU INSTITUTE OF ENGINEERING AND TECHNOLOGY
Department of Computer Science and Engineering

### Real-Time Research Project - Review 2

**Project Title:** AI Patient Care Assistant

**Guide Name:** <<Guide Name>>
**Designation:** <<Designation>>

**Student Names:**
- <<Name of Student 1>> (<<Roll No.1>>)
- <<Name of Student 2>> (<<Roll No.2>>)
- <<Name of Student 3>> (<<Roll No.3>>)
- <<Name of Student 4>> (<<Roll No.4>>)

**Domain:** Healthcare AI / Medical Informatics
**Batch No:** <<Batch No.>>

---

## 1) Abstract

This project implements an AI-driven healthcare dashboard using Streamlit, Python, and machine learning. The system allows users to register patient data, capture and interpret symptoms through text or voice, predict possible diseases, monitor vital signs, analyze medical PDF reports, and send emergency alerts. It is designed for real-time use in a local environment and demonstrates how AI can assist in early risk detection and patient monitoring.

## 2) Introduction

Health technology is evolving rapidly, and accurate symptom analysis with intelligent alerting can support medical decision-making. The AI Patient Care Assistant aims to provide a smart interface for patient registration, symptom-based disease inference, vital sign tracking, and report analysis. The application integrates speech recognition, natural language processing, machine learning, and database storage to create a practical healthcare support tool.

## 3) System Requirements

### Software Requirements
- Python 3.10+
- Streamlit
- scikit-learn
- pandas
- numpy
- spaCy
- PyMuPDF
- SpeechRecognition
- pyttsx3
- python-dotenv
- SQLite (bundled with Python)

### Hardware Requirements
- Windows PC or laptop
- Microphone for voice input
- Internet connection for Google speech recognition if voice transcription is used
- Enough disk space to store the local model artifacts and database files

## 4) Architecture Diagram

### Logical Architecture
- **Client UI:** Streamlit app in `app.py`
- **Backend AI Layer:** `ai_backend.py` for prediction, speech, risk evaluation, and email alerts
- **Database Layer:** `database.py` using SQLite to store patient profiles and vitals
- **Model Training:** `train_models.py` to build and save the ML model and vectorizer
- **Utilities:** `utils/` folder for PDF analysis, NLP helper functions, and audio transcription

### Data Flow
1. User registers patient data through the app.
2. Patient information is saved to the local SQLite database.
3. Symptom input is captured as text or voice.
4. The symptom text is passed to the AI model for disease prediction.
5. Predicted disease and vitals are evaluated for risk.
6. Emergency emails can be triggered if the risk is severe.
7. PDF report uploads are processed for abnormal biomarker detection.

## 5) Methodology

### Development Approach
- **Requirement Analysis:** Identified core healthcare features: patient registration, symptom analysis, vitals tracking, report analysis, and alerts.
- **Module Design:** Partitioned the system into UI, database, AI backend, and utility modules.
- **Data Preparation:** Added support for local symptom-disease CSV datasets and a synthetic dataset fallback.
- **Model Training:** Used TF-IDF vectorization and Random Forest classification for disease prediction.
- **Validation:** Performed train/test split and cross-validation to verify model performance.

### Technologies Used
- Streamlit for the frontend dashboard
- scikit-learn for the prediction model
- spaCy for NLP symptom extraction
- PyMuPDF for PDF text extraction
- SpeechRecognition and pyttsx3 for voice input and output
- Python standard SQLite library for data persistence

## 6) Implementation Details

### `app.py`
- Implements the Streamlit frontend with four pages:
  - Registration
  - Health Checkup
  - Vitals Dashboard
  - Report AI Analyst
- Uses custom CSS for polished UI styling.
- Loads patient history and vitals from the SQLite database.
- Displays charts for recent vitals trends.
- Uses `speak()` and `listen_symptoms()` from `ai_backend.py` for voice guidance.

### `ai_backend.py`
- Loads the trained `vectorizer.pkl` and `rf_model.pkl` from `models/`.
- Predicts disease from symptom text.
- Computes risk levels based on disease severity and vitals.
- Provides medication recommendations for detected diseases.
- Sends emergency emails through Gmail SMTP if severe conditions are detected.

### `database.py`
- Creates two tables: `patients` and `vitals`.
- Provides functions to add and retrieve patient details and vital records.
- Ensures the database is initialized when the app starts.

### `train_models.py`
- Loads a local CSV dataset from `data/` if available.
- Falls back to a synthetic dataset if no CSV file exists.
- Vectorizes symptoms using TF-IDF.
- Trains a RandomForestClassifier.
- Saves the trained model and vectorizer to `models/`.
- Writes validation metrics to `models/metrics.json`.

### Utility Modules
- `utils/nlp_symptoms.py`: Extracts common symptoms from text using spaCy.
- `utils/pdf_analyzer.py`: Parses PDF reports and detects abnormal medical terms.
- `utils/email_config.py`: Loads SMTP credentials from a `.env` file.
- `utils/audio_proc.py`: Converts audio bytes to text with Google Speech Recognition.

## 7) Team Contributions

| Team Member | Contribution Area | Work Completed |
|---|---|---|
| <<Name of Student 1>> | Frontend and User Interface | Designed and implemented the Streamlit dashboard in `app.py`, including login flow, patient registration, health checkup page, vitals dashboard, report upload page, navigation, and custom UI styling. |
| <<Name of Student 2>> | AI Backend and Disease Prediction | Developed the AI backend logic in `ai_backend.py`, including symptom normalization, disease prediction, health chatbot responses, risk evaluation, medication suggestions, text-to-speech support, and emergency alert logic. |
| <<Name of Student 3>> | Database and Patient Records | Implemented SQLite database support in `database.py`, including patient registration storage, vitals storage, database initialization, patient retrieval, and vitals history retrieval for dashboard visualization. |
| <<Name of Student 4>> | Model Training, Utilities, and Testing | Worked on `train_models.py`, dataset loading, TF-IDF vectorization, Random Forest training, model artifact generation, validation metrics, PDF analysis utilities, audio transcription helpers, and unit testing. |

### Combined Team Work
- Integrated all modules into a single working healthcare dashboard.
- Prepared the project documentation, final review report, and setup instructions.
- Tested the core workflows: patient registration, symptom prediction, vitals entry, PDF report analysis, and application startup.
- Reviewed future enhancement ideas and project limitations.

## 8) Results

- A functional Streamlit healthcare dashboard was built.
- Patient registration and vitals tracking work with local storage.
- Symptom-based disease prediction is integrated with a trained machine learning model.
- PDF medical report analysis can detect abnormal biomarker patterns.
- Emergency email alerts are generated for severe conditions when configured properly.

## 9) Conclusions

The project successfully demonstrates how AI can enhance patient monitoring and early symptom detection. It combines multiple technologies into a single application that is easy to run locally. The system is a strong foundation for further improvements in medical decision support.

## 10) Future Enhancements

- Integrate real clinical symptom datasets for better model accuracy.
- Add user authentication and role-based access control.
- Deploy the app as a web service with secure hosting.
- Add a mobile-friendly responsive UI or mobile app front-end.
- Use a proper medical ontology for more advanced symptom-disease mapping.
- Integrate live remote monitoring sensors or wearable data.

## 11) References

- Streamlit documentation
- scikit-learn documentation
- spaCy documentation
- PyMuPDF documentation
- SpeechRecognition documentation
- SQLite database reference
- Project-specific source files in the workspace
