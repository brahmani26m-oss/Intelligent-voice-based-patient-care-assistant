import html
import os

import streamlit as st
import pandas as pd
from ai_backend import (
    speak, predict_disease, listen_symptoms,
    evaluate_risk, evaluate_vitals_risk, send_emergency_email, get_nearby_hospitals,
    generate_health_chat_response
)
from database import add_patient, add_vitals, get_all_patients, get_vitals, init_db
from utils.pdf_analyzer import analyze_pdf
from streamlit_option_menu import option_menu

try:
    from streamlit_mic_recorder import mic_recorder
except ImportError:
    mic_recorder = None

# ----------------- PAGE CONFIG -----------------
st.set_page_config(
    page_title="Healthcare Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session states
if 'recorded_symptoms' not in st.session_state:
    st.session_state.recorded_symptoms = ""
if 'mic_error_message' not in st.session_state:
    st.session_state.mic_error_message = ""
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ""

# Ensure database tables are created before the app starts
init_db()

# ----------------- AUTHENTICATION -----------------
if not st.session_state.logged_in:
    st.markdown("""
    <style>
        body { background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%); }
        .login-container { 
            max-width: 400px; 
            margin: 100px auto; 
            padding: 40px; 
            background: rgba(255, 255, 255, 0.95); 
            border-radius: 16px; 
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1); 
            border: 1px solid rgba(0, 0, 0, 0.08);
        }
        .login-title { 
            text-align: center; 
            color: #1e293b; 
            font-size: 2rem; 
            margin-bottom: 30px; 
        }
    </style>
    """, unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<h1 class="login-title">🔐 CareAI Login</h1>', unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            login_btn = st.form_submit_button("Login", type="primary", use_container_width=True)
            
            if login_btn:
                if username == "admin" and password == "admin":
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid credentials. Try admin/admin")
        
        st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

def logout():
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.rerun()

def is_microphone_error(response: str) -> bool:
    error_markers = ["❌", "⚠️", "ERROR", "⏰", "Could not understand", "No text captured", "Internet/API Error"]
    return any(marker in response for marker in error_markers)

# ----------------- CUSTOM CSS -----------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Outfit:wght@300;400;600;800&display=swap');

    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', sans-serif;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif !important;
    }

    /* Premium Gradient Background */
    .stApp {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 50%, #cbd5e1 100%);
        background-attachment: fixed;
    }
    
    /* Elegant Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(255, 255, 255, 0.98);
        border-right: 1px solid rgba(0, 0, 0, 0.08);
        box-shadow: 2px 0 10px rgba(0, 0, 0, 0.05);
    }
    
    /* Crystal Glassmorphism Container */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: rgba(255, 255, 255, 0.9) !important;
        backdrop-filter: blur(10px) saturate(180%) !important;
        -webkit-backdrop-filter: blur(10px) saturate(180%) !important;
        border-radius: 16px !important;
        border: 1px solid rgba(0, 0, 0, 0.08) !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08) !important;
        padding: 2rem !important;
        margin-bottom: 1.5rem !important;
    }
    
    /* Modern Input Fields */
    .stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] {
        background-color: rgba(255, 255, 255, 0.9) !important;
        border: 1px solid rgba(14, 165, 233, 0.2) !important;
        border-radius: 12px !important;
        font-size: 1rem !important;
    }
    
    .stTextInput input:focus {
        border-color: #0ea5e9 !important;
        box-shadow: 0 0 0 2px rgba(14, 165, 233, 0.2) !important;
    }
    
    /* Dynamic Primary Buttons */
    button[kind="primary"] {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.025em !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.25) !important;
    }
    
    button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(37, 99, 235, 0.3) !important;
    }

    button[kind="primary"]:active {
        transform: translateY(0) scale(0.98) !important;
    }
    
    /* Title Stylings */
    h1 { 
        color: #1e293b; 
        font-weight: 800; 
        font-size: 2.8rem !important;
        letter-spacing: -1.5px !important;
        margin-bottom: 0.5rem; 
    }
    
    .subtitle { 
        color: #64748b; 
        font-size: 1.2rem; 
        font-weight: 400;
        margin-bottom: 2.5rem; 
    }
    
    /* Metric Card Customization */
    div[data-testid="stMetric"] {
        background: white !important;
        padding: 20px !important;
        border-radius: 16px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05) !important;
        border: 1px solid #f1f5f9 !important;
    }
    
    /* Pulse Animation for Recording */
    @keyframes pulse-red {
        0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.7); }
        70% { transform: scale(1); box-shadow: 0 0 0 10px rgba(239, 68, 68, 0); }
        100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
    }
    .recording-active {
        animation: pulse-red 2s infinite;
        border: 2px solid #ef4444 !important;
    }

    /* Tab Customization */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background-color: transparent !important;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: white;
        border-radius: 12px;
        padding: 0 24px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.02);
    }
    .stTabs [aria-selected="true"] {
        background-color: #0ea5e9 !important;
        color: white !important;
    }

</style>
""", unsafe_allow_html=True)

# ----------------- LEFT SIDEBAR -----------------
with st.sidebar:
    st.markdown("""
        <div style='text-align: center; margin-top: -20px;'>
            <img src='https://cdn-icons-png.flaticon.com/512/2966/2966327.png' width='100' style='filter: drop-shadow(0 10px 15px rgba(0,0,0,0.1));'>
            <h2 style='color: #1e293b; font-size: 1.5rem; margin-top: 15px; margin-bottom: 25px;'>CareAI Pro</h2>
        </div>
    """, unsafe_allow_html=True)
    
    page = option_menu(
        menu_title=None,
        options=["Registration", "Health Checkup", "Vitals Dashboard", "AI Chatbot", "Report AI Analyst"],
        icons=["person-plus", "heart-pulse", "activity", "chat-dots", "file-earmark-medical"],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#64748b", "font-size": "18px"}, 
            "nav-link": {"font-size": "16px", "text-align": "left", "margin":"5px", "--hover-color": "#f1f5f9", "border-radius": "10px"},
            "nav-link-selected": {"background-color": "#2563eb", "color": "white", "font-weight": "600"},
        }
    )
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    with st.container():
        st.markdown("""
            <div style='background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); padding: 15px; border-radius: 12px; border: 1px solid #bfdbfe;'>
                <p style='color: #1e40af; font-size: 13px; font-weight: 600; margin-bottom: 5px;'>System Status</p>
                <p style='color: #3b82f6; font-size: 12px;'>● AI Models: Online</p>
                <p style='color: #3b82f6; font-size: 12px;'>● DB Sync: Active</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    if st.button("🚪 Logout", use_container_width=True, type="secondary"):
        logout()
    st.markdown("<div style='color: #94a3b8; font-size: 11px; text-align: center;'>AI Patient Assistant v2.5<br>© 2026 Healthcare Systems</div>", unsafe_allow_html=True)

# ----------------- REGISTRATION PAGE -----------------
if page == "Registration":
    st.markdown("<h1>🛡️ Patient Registration</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Create your digital health profile for personalized care alerts.</p>", unsafe_allow_html=True)
    
    with st.container():
        st.markdown("<h4 style='margin-bottom: 20px;'>🎤 Voice-Guided Assistance</h4>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("🔊 Hear Name Prompt", type="primary", use_container_width=True): speak("Please tell me your full name.")
        with c2:
            if st.button("🔊 Hear Phone Prompt", type="primary", use_container_width=True): speak("Please provide your phone number.")
        with c3:
            if st.button("🔊 Hear Location Prompt", type="primary", use_container_width=True): speak("What city are you located in?")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    with st.form("registration_form", clear_on_submit=False):
        st.markdown("<h4>📋 Medical Profile Details</h4>", unsafe_allow_html=True)
        col_l, col_r = st.columns(2)
        with col_l:
            name = st.text_input("👤 Full Name", placeholder="e.g. John Doe")
            age = st.number_input("🎂 Age", min_value=0, max_value=120, value=30, step=1)
            phone = st.text_input("📱 Phone Number (REQUIRED)", placeholder="e.g. 9876543210")
        with col_r:
            email = st.text_input("📧 Caregiver Email", placeholder="e.g. caregiver@email.com")
            city = st.text_input("📍 City / Area", placeholder="e.g. Hyderabad")
            conditions = st.text_area("🩺 Pre-existing Conditions", value="None", height=115)
            
        st.markdown("<div style='text-align: right;'>", unsafe_allow_html=True)
        submitted = st.form_submit_button("Complete Registration", type="primary", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        if submitted:
            if name and phone:
                p_id = add_patient(name, age, phone, city, email, conditions)
                success_msg = f"Patient registration complete! Welcome {name}."
                st.success(f"✅ {success_msg}")
                speak(success_msg)
            else:
                st.error("Please fill required fields: Name and Phone")

# ----------------- HEALTH CHECKUP PAGE -----------------
elif page == "Health Checkup":
    st.markdown("<h1>🩺 AI Health Checkup</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Describe your symptoms and our AI will evaluate potential risks.</p>", unsafe_allow_html=True)

    patients = get_all_patients()
    selected_patient = None
    if patients:
        patient_names = [f"{row[1]} ({row[4] or 'No city'})" for row in patients]
        selected_label = st.selectbox("Select Patient Profile", patient_names)
        selected_patient = patients[patient_names.index(selected_label)]
    else:
        st.warning("Please register a patient first to enable caregiver alerts and patient-specific risk context.")

    c_btns, _ = st.columns([1, 1.5])
    with c_btns:
        if st.button("🔊 Hear Checkup Instructions", type="primary", use_container_width=True):
            speak("How can I help you today? Please describe your symptoms clearly or type them in the text box.")
    
    # Microphone status notice
    st.info("**NOTE:** If microphone is not working, simply type your symptoms below. The app works perfectly with text input!")
    if st.session_state.mic_error_message:
        st.warning(f"**Microphone issue detected:** {st.session_state.mic_error_message} Please use the text box below instead.")
    
    with st.container():
        st.markdown("### 🎤 Symptom Input")
        st.info("💡 Tip: You can mention specific pains, duration, or unusual sensations.")
        
        col_rec, col_text = st.columns([1, 2])
        
        with col_rec:
            st.write(" ") # Padding
            st.write(" ") # Padding
            if st.button("🔴 Start Recording", use_container_width=True, type="secondary"):
                with st.spinner("🎤 AI is listening... Speak now!"):
                    text = listen_symptoms()
                    
                    if is_microphone_error(text):
                        st.session_state.mic_error_message = text
                        st.session_state.recorded_symptoms = ""
                        st.error(f"Recording Failed: {text}")
                        st.warning("**Troubleshooting Tips:**\n- Ensure your microphone is connected and working\n- Check Windows Sound Settings\n- Try speaking louder and clearer\n- Move closer to the microphone\n- Make sure the correct microphone is selected for your browser or OS")
                    else:
                        st.session_state.recorded_symptoms = text
                        st.session_state.mic_error_message = ""
                        st.success(f"✅ Recorded: '{text}'")
                        st.rerun()

        with col_text:
            user_text = st.text_area("Detecting symptoms...", value=st.session_state.recorded_symptoms, height=150, placeholder="e.g. I have a severe headache and persistent fever since morning...")
            
    c_act1, c_act2, _ = st.columns([1, 1, 1.5])
    with c_act1:
        analyze_btn = st.button("🚀 Analyze Health", type="primary", use_container_width=True)
    with c_act2:
        if st.button("🧹 Clear Input", type="secondary", use_container_width=True):
            st.session_state.recorded_symptoms = ""
            st.rerun()
            
    if analyze_btn:
        if user_text:
            with st.status("🔍 Analyzing symptoms and evaluating risks...", expanded=True) as status:
                pred = predict_disease(user_text)
                disease = pred['disease']
                confidence = pred['confidence']
                
                # Check for critical keywords
                user_text_lower = user_text.lower()
                if "heart" in user_text_lower or ("chest" in user_text_lower and "pain" in user_text_lower):
                    disease = "Heart Disease"
                    confidence = 98.0
                elif "numb" in user_text_lower or ("trouble" in user_text_lower and "speak" in user_text_lower):
                    disease = "Stroke"
                    confidence = 98.0
                elif "pancreatitis" in user_text_lower or ("abdominal" in user_text_lower and "pain" in user_text_lower and "severe" in user_text_lower):
                    disease = "Pancreatitis"
                    confidence = 95.0
                
                status.update(label="✅ Analysis Complete", state="complete", expanded=False)

            st.markdown(f"### Predicted Result: <span style='color: #0ea5e9;'>{disease}</span>", unsafe_allow_html=True)
            st.progress(confidence / 100.0)
            st.write(f"**Confidence Level:** {confidence}%")
            
            # Fetch latest vitals for risk score
            v_temp, v_sys, v_pulse = 98.6, 120, 75
            patients = get_all_patients()
            if patients:
                vitals_hist = get_vitals(patients[0][0], limit=1)
                if vitals_hist:
                    v_temp, v_pulse, bp, _, _ = vitals_hist[0]
                    if '/' in bp:
                        v_sys = int(bp.split('/')[0])
                        
            risk = evaluate_risk(disease, v_temp, v_sys, v_pulse)
            risk_lvl = risk['risk_level']
            
            # Visual Risk Level
            color = "#10b981" if risk_lvl == "MILD" else "#f59e0b" if risk_lvl == "MODERATE" else "#ef4444"
            st.markdown(f"""
                <div style='background: {color}15; padding: 25px; border-radius: 15px; border-left: 5px solid {color};'>
                    <h3 style='color: {color}; margin-top: 0;'>{risk_lvl} RISK LEVEL</h3>
                    <p style='margin-bottom: 5px;'><b>Medications:</b> {risk['medications']}</p>
                    <p><b>Required Action:</b> {risk['action']}</p>
                </div>
            """, unsafe_allow_html=True)
            
            # VOICE FEEDBACK
            voice_out = f"Your predicted condition is {disease} with a {risk_lvl} risk level. {risk['action']}. Recommended medications include {risk['medications']}."
            speak(voice_out)
            
            if risk_lvl == "SEVERE":
                # Emergency Info...
                patient_city = "your current city"
                target_email = "caregiver@example.com"
                p_name = "Patient"
                patients = get_all_patients()
                if patients:
                    latest_patient = patients[0]
                    p_name = latest_patient[1]
                    patient_city = latest_patient[4]
                    target_email = latest_patient[5]
                
                st.markdown("<br>", unsafe_allow_html=True)
                with st.container():
                    st.markdown(f"### 🏥 Emergency Response (in {patient_city})")
                    hospitals, maps_link = get_nearby_hospitals(patient_city)
                    for h in hospitals:
                        st.write(f"- 🚑 **{h['name']}** ({h['distance']}) - 📞 {h['contact']}")
                    st.markdown(f"[📍 Open Google Maps]({maps_link})")
                    
                    st.markdown("### 📧 Caregiver Alert")
                    with st.spinner("Dispatching Emergency Email..."):
                        success, status_msg = send_emergency_email(p_name, disease, risk_lvl, risk['action'], target_email)
                        if success:
                            st.success(f"✅ Alert successfully sent to {target_email}.")
                        else:
                            st.error(f"❌ Failed to send alert: {status_msg}")
        else:
            st.error("Please enter a symptom description first.")

# ----------------- VITALS DASHBOARD PAGE -----------------
elif page == "Vitals Dashboard":
    st.markdown("<h1>💕 Vitals Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Track your daily health metrics</p>", unsafe_allow_html=True)
    
    # Allow Vitals input
    patients = get_all_patients()
    patient_map = {row[1]: row[0] for row in patients}
    
    with st.expander("➕ Save New Vitals"):
        if patients:
            with st.form("vitals_form"):
                sel_patient = st.selectbox("Select Patient", options=list(patient_map.keys()))
                vc1, vc2, vc3, vc4 = st.columns(4)
                with vc1: temp_input = st.number_input("Temperature", value=98.6)
                with vc2: pulse_input = st.number_input("Pulse", value=72)
                with vc3: bp_input = st.text_input("Blood Pressure", value="120/80")
                with vc4: bs_input = st.number_input("Blood Sugar (mg/dL)", value=90)
                if st.form_submit_button("Save Vitals", type="primary"):
                    patient_id = patient_map[sel_patient]
                    add_vitals(patient_id, temp_input, pulse_input, bp_input, bs_input)
                    st.success("Vitals Saved successfully!")
                    speak(f"Vitals for {sel_patient} have been recorded successfully.")
                    
                    # Check for high-risk vitals and send emergency email to caregiver
                    try:
                        bp_parts = bp_input.split('/')
                        systolic_bp = int(bp_parts[0]) if len(bp_parts) > 0 else 0
                        diastolic_bp = int(bp_parts[1]) if len(bp_parts) > 1 else 0
                        
                        # Evaluate vitals risk
                        vitals_risk = evaluate_vitals_risk(temp_input, systolic_bp, diastolic_bp, pulse_input)
                        
                        # Send emergency email if critical
                        if vitals_risk["risk_level"] == "CRITICAL":
                            # Find patient caregiver email
                            for patient_row in patients:
                                if patient_row[0] == patient_id:
                                    caregiver_email = patient_row[5]
                                    if caregiver_email:
                                        with st.spinner("⚠️ Sending Critical Vitals Alert to Caregiver..."):
                                            success, msg = send_emergency_email(
                                                sel_patient,
                                                "Critical Vitals Abnormality",
                                                "CRITICAL",
                                                f"Temp: {temp_input}°F | BP: {bp_input} | Pulse: {pulse_input} bpm\n\n{vitals_risk['action']}",
                                                caregiver_email
                                            )
                                            if success:
                                                st.warning(f"🚨 CRITICAL ALERT: Emergency email sent to caregiver at {caregiver_email}")
                                            else:
                                                st.error(f"Failed to send alert: {msg}")
                                    break
                    except Exception as e:
                        print(f"Vitals alert error: {e}")
        else:
            st.warning("Please register a patient first.")

    # Show metrics for mostly recent logic or default
    v_temp, v_pulse, v_sys, v_dia, v_bs = 98.6, 72, "120", "80", 90
    vitals_history = []
    
    if patients:
        default_pid = list(patient_map.values())[0]
        vitals_history = get_vitals(default_pid, limit=7)
        if vitals_history:
            v_temp, v_pulse, bp, v_bs, _ = vitals_history[0]
            if '/' in bp:
                v_sys, v_dia = bp.split('/')

    def metric_card(title, value, unit, icon, color):
        st.markdown(f"""
            <div style='background: white; padding: 20px 10px; border-radius: 20px; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05); border: 1px solid #f1f5f9; text-align: center; width: 100%; min-height: 160px; display: flex; flex-direction: column; align-items: center; justify-content: center;'>
                <div style='background: {color}15; width: 50px; height: 50px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 24px; margin-bottom: 12px;'>{icon}</div>
                <p style='margin: 0; color: #1e293b; font-size: 24px; font-weight: 800; line-height: 1;'>{value}<span style='font-size: 14px; font-weight: 500; color: #94a3b8; margin-left: 2px;'>{unit}</span></p>
                <p style='margin: 5px 0 0 0; color: #64748b; font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;'>{title}</p>
            </div>
        """, unsafe_allow_html=True)

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1: metric_card("Temperature", v_temp, "°F", "🌡️", "#f43f5e")
    with col2: metric_card("Pulse Rate", v_pulse, "bpm", "💓", "#3b82f6")
    with col3: metric_card("Systolic BP", v_sys, "mmHg", "🩸", "#10b981")
    with col4: metric_card("Diastolic BP", v_dia, "mmHg", "🩸", "#8b5cf6")
    with col5: metric_card("Blood Sugar", v_bs, "mg/dL", "🩸", "#f59e0b")
        
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.divider()
    st.markdown("<h3>📈 Vitals Trend (Last 7 Readings)</h3>", unsafe_allow_html=True)
    
    c_chart1, c_chart2, c_chart3 = st.columns(3)
    
    temp_list = [v[0] for v in reversed(vitals_history)] if vitals_history else [98.6]*7
    pulse_list = [v[1] for v in reversed(vitals_history)] if vitals_history else [72]*7
    bs_list = [v[3] if v[3] else 90 for v in reversed(vitals_history)] if vitals_history else [90]*7
    
    temp_df = pd.DataFrame(temp_list, columns=["Temperature (°F)"])
    pulse_df = pd.DataFrame(pulse_list, columns=["Pulse Rate (bpm)"])
    bs_df = pd.DataFrame(bs_list, columns=["Blood Sugar (mg/dL)"])
    
    with c_chart1:
        st.markdown("**🌡️ Temperature (°F)**")
        st.line_chart(temp_df, color="#f43f5e", height=280)
    with c_chart2:
        st.markdown("**💓 Pulse Rate (bpm)**")
        st.line_chart(pulse_df, color="#3b82f6", height=280)
    with c_chart3:
        st.markdown("**🩸 Blood Sugar (mg/dL)**")
        st.line_chart(bs_df, color="#f59e0b", height=280)

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.divider()

# ----------------- AI CHATBOT PAGE -----------------
elif page == "AI Chatbot":
    st.markdown("<h1>🤖 AI Health Assistant</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Ask me anything about health, symptoms, or medical advice.</p>", unsafe_allow_html=True)
    
    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Chat container
    chat_container = st.container(height=400)
    with chat_container:
        for message in st.session_state.chat_history:
            safe_content = html.escape(message['content'])
            if message['role'] == 'user':
                st.markdown(f"<div style='text-align: right; margin: 10px 0;'><div style='display: inline-block; background: #0ea5e9; color: white; padding: 10px 15px; border-radius: 15px; max-width: 70%;'>{safe_content}</div></div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div style='text-align: left; margin: 10px 0;'><div style='display: inline-block; background: #f1f5f9; color: #1e293b; padding: 10px 15px; border-radius: 15px; max-width: 70%;'>{safe_content}</div></div>", unsafe_allow_html=True)
    
    # Input area
    with st.container():
        col_input, col_send = st.columns([4, 1])
        with col_input:
            user_input = st.text_input("Type your health question here...", key="chat_input", label_visibility="collapsed")
        with col_send:
            send_btn = st.button("Send", type="primary", use_container_width=True)
        
        if send_btn and user_input:
            # Add user message
            st.session_state.chat_history.append({'role': 'user', 'content': user_input})
            
            # Generate AI response
            with st.spinner("AI is thinking..."):
                # Kept for compatibility with older sessions; final response comes from the backend engine below.
                if False:
                    response = "Regarding blood-related queries: Blood pressure should be monitored regularly. Normal range is 120/80 mmHg. For blood sugar, fasting should be 70-100 mg/dL. If you have concerns, consult a doctor."
                elif False:
                    response = "For fever: Rest, stay hydrated, take acetaminophen if needed. If fever >103°F or persists >3 days, see a doctor."
                elif False:
                    response = "Headache remedies: Rest in dark room, hydrate, over-the-counter pain relievers. If severe or with other symptoms, seek medical attention."
                else:
                    response = "I'm here to help with health questions. Please provide more details about your symptoms or concerns for better advice."
            
            response = generate_health_chat_response(user_input)
            st.session_state.chat_history.append({'role': 'assistant', 'content': response})
            st.rerun()
        
        if st.button("Clear Chat", type="secondary"):
            st.session_state.chat_history = []
            st.rerun()

# ----------------- REPORT AI ANALYST PAGE -----------------
elif page == "Report AI Analyst":
    st.markdown("<h1>📄 AI Medical Analyst</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Upload your medical reports for intelligent biomarker extraction and risk assessment.</p>", unsafe_allow_html=True)
    
    with st.container():
        st.write("### 📤 Document Upload")
        st.markdown("""
            <div style='border: 2px dashed #cbd5e1; padding: 40px; border-radius: 20px; text-align: center; background: rgba(255,255,255,0.5);'>
                <p style='color: #64748b; font-size: 16px;'>Drag and drop your PDF lab results here</p>
            </div>
        """, unsafe_allow_html=True)
        uploaded = st.file_uploader("Upload PDF", label_visibility="collapsed", type=["pdf"])
        
        if uploaded:
            st.markdown("<br>", unsafe_allow_html=True)
            with st.status("🧠 Initializing Neural Parser...", expanded=True) as status:
                st.write("Reading document structure...")
                temp_path = "temp_report.pdf"
                with open(temp_path, "wb") as f:
                    f.write(uploaded.getbuffer())
                
                st.write("Extracting clinical biomarkers...")
                raw_text, results = analyze_pdf(temp_path)
                
                status.update(label="✅ Lab Report Analysis Complete", state="complete", expanded=False)
                
                if "error" in results:
                    st.error(f"Analysis failed: {results['error']}")
                else:
                    st.success("Analysis successful!")
                    
                    c_sum, c_sev = st.columns([2, 1])
                    with c_sum:
                        st.markdown(f"**Clinical Summary:** {results['summary']}")
                    with c_sev:
                        st.markdown(f"**AI Severity:** `{results['severity']}`")
                    
                    if results['abnormal_values']:
                        st.warning("⚠️ **Abnormal Bio-Markers Detected:**")
                        cols = st.columns(3)
                        for i, val in enumerate(results['abnormal_values']):
                            cols[i % 3].markdown(f"- `{val}`")
                    
                    st.markdown("**Medical Suggestions:**")
                    st.info(results['suggestions'])
                    
                    report_voice = f"Medical report analysis complete. The summary is: {results['summary']}. Severity is {results['severity']}."
                    speak(report_voice)
                    
                    st.markdown("**Raw Extracted Data:**")
                    st.text(raw_text[:3000])

                if os.path.exists(temp_path):
                    os.remove(temp_path)
