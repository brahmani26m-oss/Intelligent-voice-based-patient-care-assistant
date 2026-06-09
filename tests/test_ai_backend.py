import os
import tempfile
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

import ai_backend
import train_models


class AIBackendTest(unittest.TestCase):
    def test_predict_disease_returns_expected_fields(self):
        cwd = os.getcwd()
        tmp_dir = tempfile.mkdtemp()
        try:
            os.chdir(tmp_dir)
            train_models.create_and_train_model()
            result = ai_backend.predict_disease("I have fever and headache")
            self.assertIn('disease', result)
            self.assertIn('confidence', result)
            self.assertIn('top_3', result)
            self.assertIsInstance(result['top_3'], list)
        finally:
            os.chdir(cwd)
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_send_emergency_email_missing_credentials(self):
        original_email = ai_backend.OWNER_EMAIL
        original_password = ai_backend.OWNER_PASSWORD
        ai_backend.OWNER_EMAIL = ''
        ai_backend.OWNER_PASSWORD = ''
        success, message = ai_backend.send_emergency_email(
            'Test Patient', 'Fever', 'SEVERE', 'Seek care immediately.', 'test@example.com'
        )
        self.assertFalse(success)
        self.assertIn('authentication failed', message.lower())
        ai_backend.OWNER_EMAIL = original_email
        ai_backend.OWNER_PASSWORD = original_password

    def test_chatbot_escalates_emergency_symptoms(self):
        response = ai_backend.generate_health_chat_response("I have chest pain and shortness of breath")
        self.assertIn("urgent", response.lower())
        self.assertIn("emergency", response.lower())

    def test_chatbot_handles_blood_pressure_topic(self):
        response = ai_backend.generate_health_chat_response("What is normal blood pressure?")
        self.assertIn("120/80", response)
        self.assertIn("140/90", response)

    def test_chatbot_requests_detail_for_short_question(self):
        response = ai_backend.generate_health_chat_response("pain")
        self.assertIn("more detail", response.lower())


if __name__ == '__main__':
    unittest.main()
