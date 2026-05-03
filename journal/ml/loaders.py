import os
import joblib
from django.conf import settings


ML_DIR = os.path.join(settings.BASE_DIR, "journal", "ml", "models")


def load_knn_assets():
    model = joblib.load(os.path.join(ML_DIR, "knn_model.pkl"))
    scaler = joblib.load(os.path.join(ML_DIR, "knn_scaler.pkl"))
    features = joblib.load(os.path.join(ML_DIR, "knn_features.pkl"))
    return model, scaler, features