import os
import tempfile
import shutil
import unittest
from pathlib import Path

import train_models


class TrainModelsTest(unittest.TestCase):
    def test_train_and_save_metrics(self):
        cwd = os.getcwd()
        tmp_dir = tempfile.mkdtemp()
        try:
            os.chdir(tmp_dir)
            metrics = train_models.create_and_train_model()
            models_path = Path(tmp_dir) / 'models'
            self.assertTrue((models_path / 'rf_model.pkl').exists())
            self.assertTrue((models_path / 'vectorizer.pkl').exists())
            self.assertTrue((models_path / 'metrics.json').exists())
            self.assertIsInstance(metrics.get('accuracy'), float)
            self.assertGreaterEqual(metrics['accuracy'], 0.0)
            self.assertLessEqual(metrics['accuracy'], 1.0)
        finally:
            os.chdir(cwd)
            shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
