def analyze_vitals_logic(temp: float, pulse: int, sys_bp: int, dia_bp: int):
    insights = []
    risk_score = 0
    
    # Temperature ranges (Fahrenheit)
    if temp > 100.4:
        insights.append(f"Fever detected ({temp}°F).")
        risk_score += 2
    elif temp < 97.0:
        insights.append(f"Low body temperature ({temp}°F).")
        risk_score += 1
        
    # Pulse ranges (bpm)
    if pulse > 100:
        insights.append(f"Tachycardia detected. High resting heart rate ({pulse} bpm).")
        risk_score += 2
    elif pulse < 60:
        insights.append(f"Bradycardia detected. Low resting heart rate ({pulse} bpm).")
        risk_score += 1
        
    # Blood Pressure ranges
    if sys_bp >= 180 or dia_bp >= 120:
        insights.append("Hypertensive Crisis! Immediate medical attention needed.")
        risk_score += 5
    elif sys_bp >= 140 or dia_bp >= 90:
        insights.append("High Blood Pressure Stage 2.")
        risk_score += 3
    elif sys_bp >= 130 or dia_bp >= 80:
        insights.append("High Blood Pressure Stage 1.")
        risk_score += 2
        
    if risk_score == 0:
        insights.append("All vitals are within normal biological ranges.")
        
    risk_level = "Critical" if risk_score >= 5 else "Warning" if risk_score >= 2 else "Normal"
    
    return {"status": risk_level, "risk_level": risk_level, "insights": insights}
