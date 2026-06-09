import fitz  # PyMuPDF
import re

def analyze_pdf(pdf_path):
    """
    Extracts text from PDF and analyzes it for standard abnormal medical metrics.
    """
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
            
        text_lower = text.lower()
        abnormal_values = []
        severity = "Low"
        
        # Simulated extraction of typical medical ranges (Glucose, LDL, Hemoglobin)
        if re.search(r'glucose.*(1[3-9]\d|2\d\d)', text_lower):
            abnormal_values.append("High Glucose Detected (> 125 mg/dL)")
            severity = "Medium"
        if re.search(r'ldl.*(1[6-9]\d|2\d\d)', text_lower):
            abnormal_values.append("High LDL Cholesterol Detected (> 160 mg/dL)")
            severity = "Medium"
        if re.search(r'hemoglobin.*([0-9]\.[0-9]|1[0-1]\.[0-9])', text_lower):
            abnormal_values.append("Low Hemoglobin Detected (< 12 g/dL)")
            
        if "critical" in text_lower or len(abnormal_values) >= 2:
            severity = "High"
            
        analysis = {
            "summary": f"Analyzed {doc.page_count} pages of medical report.",
            "abnormal_values": abnormal_values,
            "severity": severity,
            "suggestions": "Please review highlighted abnormal values with a registered practitioner."
        }
            
        return text, analysis
    except Exception as e:
        return "", {"error": str(e)}

