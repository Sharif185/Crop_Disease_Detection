import os
import numpy as np # type: ignore
from PIL import Image
from django.conf import settings

# Path to model
MODEL_PATH = os.path.join(settings.BASE_DIR, 'accounts', 'ml_models', 'crop_disease_model.h5')

# Lazy-loaded model — not loaded at import time
_model = None

def get_model():
    """Load model on first use, not at startup."""
    global _model
    if _model is not None:
        return _model
    if not os.path.exists(MODEL_PATH):
        return None
    try:
        from tensorflow.keras.models import load_model # type: ignore
        _model = load_model(MODEL_PATH)
        return _model
    except Exception as e:
        print(f"Model load error: {e}")
        return None

CLASS_NAMES = [
    'apple_Apple_scab', 'apple_Black_rot', 'apple_Cedar_apple_rust', 'apple_healthy',
    'corn_Cercospora_leaf_spot_Gray_leaf_spot', 'corn_Common_rust', 'corn_healthy',
    'corn_healthy', 'corn_Northern_Leaf_Blight', 'pepper_Bacterial_spot', 'pepper_healthy',
    'potato_Early_blight', 'potato_healthy', 'potato_Late_blight', 'tomato_Bacterial_spot',
    'tomato_Early_blight', 'tomato_healthy', 'tomato_Late_blight', 'tomato_Leaf_Mold',
    'tomato_Septoria_leaf_spot', 'tomato_Spider_mites_Two_spotted_spider_mite',
    'tomato_Target_Spot', 'tomato_Tomato_mosaic_virus', 'tomato_Tomato_Yellow_Leaf_Curl_Virus'
]

def predict_disease(img_file):
    """Process uploaded image and return prediction."""
    model = get_model()
    if not model:
        return "Model not loaded", 0.0

    try:
        from tensorflow.keras.preprocessing import image as keras_image # type: ignore
        img = Image.open(img_file)
        img = img.resize((224, 224))
        img_array = keras_image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0) / 255.0

        preds = model.predict(img_array)
        return (
            CLASS_NAMES[np.argmax(preds[0])],
            round(100 * np.max(preds[0]), 2)
        )
    except Exception as e:
        print(f"Prediction error: {e}")
        return "Error", 0.0
