#!/usr/bin/env python
"""
Microphone Testing Script - Tests which microphone works best
"""
import speech_recognition as sr
import sys

def test_microphone(device_index=None):
    """Test if microphone can record and recognize speech"""
    r = sr.Recognizer()
    r.energy_threshold = 4000  # Lower threshold
    r.dynamic_energy_threshold = True
    
    try:
        with sr.Microphone(device_index=device_index) as source:
            print(f"\n[*] Testing Microphone {device_index}...")
            print("[*] Adjusting for background noise...")
            r.adjust_for_ambient_noise(source, duration=1)
            
            print("[*] Listening... Please SPEAK NOW (10 seconds):")
            audio = r.listen(source, timeout=10, phrase_time_limit=10)
            
            print("[*] Processing...")
            text = r.recognize_google(audio)
            print(f"[SUCCESS] Recognized: '{text}'")
            return True, text
            
    except sr.WaitTimeoutError:
        print(f"[TIMEOUT] No speech detected on device {device_index}")
        return False, "Timeout"
    except sr.UnknownValueError:
        print(f"[UNRECOGNIZED] Could not understand on device {device_index}")
        return False, "Unrecognized"
    except sr.RequestError as e:
        print(f"[API_ERROR] on device {device_index}: {e}")
        return False, f"API Error: {e}"
    except Exception as e:
        print(f"[ERROR] on device {device_index}: {e}")
        return False, str(e)

if __name__ == "__main__":
    print("="*60)
    print("       MICROPHONE TESTING TOOL")
    print("="*60)
    
    # List all microphones
    names = sr.Microphone.list_microphone_names()
    print(f"\n[INFO] Found {len(names)} audio devices:")
    for i, name in enumerate(names):
        print(f"   {i}: {name}")
    
    print("\n" + "="*60)
    print("Testing microphone devices...")
    print("="*60)
    
    # Test the most common working devices first
    test_devices = [17, 1, 5, 0, None]  # Device 17 is usually the main mic, then fallbacks
    
    for device_id in test_devices:
        if device_id is not None and device_id >= len(names):
            continue
            
        device_name = names[device_id] if device_id is not None else "Default"
        print(f"\n-> Testing Device {device_id} ({device_name})...")
        
        success, result = test_microphone(device_index=device_id)
        
        if success:
            print(f"\n[SUCCESS] WORKING MICROPHONE FOUND!")
            print(f"   Device Index: {device_id}")
            print(f"   Device Name: {device_name}")
            print(f"   Use this in your code: sr.Microphone(device_index={device_id})")
            sys.exit(0)
    
    print("\n[FAILED] No working microphone found!")
    print("\n[INFO] TROUBLESHOOTING STEPS:")
    print("   1. Open Windows Settings -> Sound")
    print("   2. Scroll to 'Input' section")
    print("   3. Click your microphone and select 'Set as default device'")
    print("   4. Run 'Volume mixer' and ensure mic is not muted")
    print("   5. Try a different microphone device")
    print("   6. Restart this script")
