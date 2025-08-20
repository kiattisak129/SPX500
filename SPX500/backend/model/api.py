# -----------------------------
# 🔹 Import Python libraries
# -----------------------------
from flask import Flask, request, jsonify
from flask_cors import CORS
from pydantic import BaseModel, Field, ValidationError
from werkzeug.exceptions import BadRequest
import joblib
import numpy as np
from datetime import date

# -----------------------------
# 🔹 Configuration
# -----------------------------
app = Flask(__name__)
CORS(app)
MODEL_PATH = "spx-model.pkl"  # ที่เก็บโมเดลที่ train ไว้

# -----------------------------
# 🔹 Load ML model at startup
# -----------------------------
try:
    model = joblib.load(MODEL_PATH)
except Exception as e:
    raise RuntimeError(f"Failed to load model: {e}")

# -----------------------------
# 🔹 Define input schema
# -----------------------------
class SPXFeatures(BaseModel):
    spx_date: date = Field(..., description="วันเดือนปี (YYYY-MM-DD)")

# -----------------------------
# 🔹 Prediction Endpoint
# -----------------------------
@app.route("/api/spx", methods=["POST"])
def predict_spx():
    try:
        data = request.get_json()
        features = SPXFeatures(**data)

        # แปลงวันเดือนปีเป็น year, month, day
        year = features.spx_date.year
        month = features.spx_date.month
        day = features.spx_date.day
        x = np.array([[year, month, day]])

        # ทำนายด้วยโมเดล
        prediction = model.predict(x)

        return jsonify({
            "status": True,
            "price": np.round(float(prediction[0]), 2),
            "unit": "Index Points"
        })

    except ValidationError as ve:
        errors = {}
        for error in ve.errors():
            field = error['loc'][0]
            msg = error['msg']
            errors.setdefault(field, []).append(msg)
        return jsonify({"status": False, "detail": errors}), 400

    except BadRequest as e:
        return jsonify({
            "status": False,
            "error": "Invalid JSON format",
            "detail": str(e)
        }), 400

    except Exception as e:
        return jsonify({"status": False, "error": str(e)}), 500

# -----------------------------
# 🔹 Run API server
# -----------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
