# ============================================
# WINDOWS MICROPHONE SETUP GUIDE
# ============================================

## STEP 1: Enable Microphone in Windows Settings

1. **Open Windows Settings**
   - Press: Windows Key + I
   - Or: Settings → System → Sound

2. **Configure Microphone Input**
   - Go to: Sound → Input devices
   - Look for "Microphone (Realtek HD Audio Mic input)" 
   - Click on it and select "Set as default device"
   - Ensure "Allow apps to access your microphone" is ON

3. **Test Microphone in Windows**
   - Sound Settings → Input devices → Microphone
   - Click "Test your microphone"
   - Speak into the microphone
   - You should see a blue bar moving

## STEP 2: Check Volume Mixer

1. Right-click Volume icon in Taskbar → Volume mixer
2. Find "Microphone (Realtek)"
3. Ensure it's NOT muted
4. Volume slider should be at 100%

## STEP 3: Check Device Manager

1. Right-click Start Menu → Device Manager
2. Expand "Audio inputs and outputs"
3. Look for "Microphone (Realtek HD Audio Mic input)"
4. If there's a yellow warning icon:
   - Right-click → Update driver
   - Search automatically for drivers

## STEP 4: Check Privacy Settings

1. Settings → Privacy & Security → Microphone
2. Ensure "Microphone access" is ON
3. Ensure "Allow apps to access your microphone" is ON
4. Find "Python" or "Streamlit" in the list
5. Toggle ON to allow microphone access

## STEP 5: Check Firefox/Browser Permissions (if using web-based)

1. Open http://localhost:8501
2. If browser asks for microphone permission: Click "Allow"
3. If not, click the lock icon next to the URL
4. Find "Microphone" and change to "Allow"

## STEP 6: Test Python Directly

Open Command Prompt and run:
```
python -c "import pyaudio; p = pyaudio.PyAudio(); print(f'Devices: {p.get_device_count()}')"
```

If this fails, you may need to install PyAudio:
```
pip install pyaudio
```

## STEP 7: If Still Not Working

Try these in Command Prompt:
```bash
# Check if microphone is recognized
python test_microphone.py

# Reinstall audio packages
pip uninstall SpeechRecognition -y
pip install SpeechRecognition==3.10.0

# Upgrade PyAudio
pip install --upgrade pyaudio
```

## ALTERNATIVE: Use Text Input Only

If microphone issues persist, the app works perfectly with text input:
1. Go to Health Checkup → Type symptoms directly
2. App will analyze text and provide predictions
3. All other features work normally

## Still Not Working?

Try:
1. Restart your computer
2. Check if microphone works in Zoom/Skype/Teams
3. Update Realtek audio drivers from Dell website
4. Use a USB microphone instead
5. Contact Dell support if hardware-level issue

