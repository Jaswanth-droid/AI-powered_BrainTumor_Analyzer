from flask import Flask, render_template, request, jsonify, send_file
import os
import io
import base64
import cv2
import numpy as np
import pickle
import pandas as pd
from detect_tumor import detect_and_localize_tumor, load_tumor_model
from PIL import Image

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024  # 32MB max upload

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_DIR = os.path.join(BASE_DIR, 'data', 'brain_tumor')

# Load Stroke Risk Model
RISK_MODEL_PATH = os.path.join(BASE_DIR, 'saved_models', 'risk_rf.pkl')
risk_model = None
if os.path.exists(RISK_MODEL_PATH):
    try:
        with open(RISK_MODEL_PATH, 'rb') as f:
            risk_model = pickle.load(f)
    except Exception as e:
        print(f"Error loading risk model: {e}")

def img_to_base64(img_bgr):
    _, buffer = cv2.imencode('.jpg', img_bgr)
    return base64.b64encode(buffer).decode('utf-8')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/detect-tumor', methods=['POST'])
def api_detect_tumor():
    try:
        image_bytes = None
        
        # Check if file uploaded or sample selected
        if 'file' in request.files and request.files['file'].filename != '':
            file = request.files['file']
            image_bytes = file.read()
            nparr = np.frombuffer(image_bytes, np.uint8)
            img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        elif 'sample' in request.json if request.is_json else 'sample' in request.form:
            sample_type = request.json.get('sample') if request.is_json else request.form.get('sample')
            sample_paths = {
                'tumor_1': os.path.join(SAMPLE_DIR, 'yes', 'Y1.jpg'),
                'tumor_2': os.path.join(SAMPLE_DIR, 'yes', 'Y10.jpg'),
                'tumor_3': os.path.join(SAMPLE_DIR, 'yes', 'Y100.JPG'),
                'normal_1': os.path.join(SAMPLE_DIR, 'no', '1 no.jpeg'),
                'normal_2': os.path.join(SAMPLE_DIR, 'no', '10 no.jpg'),
            }
            target_path = sample_paths.get(sample_type)
            if not target_path or not os.path.exists(target_path):
                return jsonify({'error': f'Sample {sample_type} not found.'}), 404
            img_bgr = cv2.imread(target_path)
        else:
            return jsonify({'error': 'No image file or sample provided.'}), 400

        if img_bgr is None:
            return jsonify({'error': 'Failed to decode image.'}), 400

        # Save temporary file for detection pipeline
        temp_input = os.path.join(BASE_DIR, 'temp_web_input.jpg')
        cv2.imwrite(temp_input, img_bgr)
        
        # Run detection and localization
        res = detect_and_localize_tumor(temp_input, output_dir=BASE_DIR)
        if not res:
            return jsonify({'error': 'Detection failed.'}), 500

        # Read generated images
        exact_box_img = cv2.imread(os.path.join(BASE_DIR, 'tumor_detection_output.jpg'))
        heatmap_img = cv2.imread(os.path.join(BASE_DIR, 'heatmap_output.jpg'))
        panel_img = cv2.imread(os.path.join(BASE_DIR, 'tumor_detection_panel.jpg'))

        # Prepare bounding box details
        box_list = []
        for idx, (bx, by, bw, bh, barea) in enumerate(res['bounding_boxes'], 1):
            box_list.append({
                'id': idx,
                'x': int(bx),
                'y': int(by),
                'width': int(bw),
                'height': int(bh),
                'center_x': int(bx + bw // 2),
                'center_y': int(by + bh // 2),
                'area_px': int(barea)
            })

        response = {
            'success': True,
            'tumor_detected': res['tumor_detected'],
            'tumor_confidence': round(res['tumor_confidence'], 2),
            'normal_confidence': round(res['normal_confidence'], 2),
            'bounding_boxes': box_list,
            'image_dimensions': {
                'width': img_bgr.shape[1],
                'height': img_bgr.shape[0]
            },
            'images': {
                'original': 'data:image/jpeg;base64,' + img_to_base64(img_bgr),
                'bounding_box': 'data:image/jpeg;base64,' + img_to_base64(exact_box_img),
                'heatmap': 'data:image/jpeg;base64,' + img_to_base64(heatmap_img),
                'panel': 'data:image/jpeg;base64,' + img_to_base64(panel_img)
            }
        }
        return jsonify(response)
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict-risk', methods=['POST'])
def api_predict_risk():
    try:
        if risk_model is None:
            return jsonify({'error': 'Stroke risk model not loaded.'}), 500

        data = request.json or request.form
        
        gender = int(data.get('gender', 1))              # 1: Male, 0: Female
        age = float(data.get('age', 50))
        hypertension = int(data.get('hypertension', 0))   # 0 or 1
        heart_disease = int(data.get('heart_disease', 0)) # 0 or 1
        ever_married = int(data.get('ever_married', 1))   # 1: Yes, 0: No
        work_type = int(data.get('work_type', 2))         # 2: Private, etc.
        residence_type = int(data.get('residence_type', 1))# 1: Urban, 0: Rural
        avg_glucose = float(data.get('avg_glucose', 100))
        bmi = float(data.get('bmi', 25.0))
        smoking_status = int(data.get('smoking_status', 0))# 0: never, 1: formerly, 2: smokes

        input_data = pd.DataFrame([{
            'gender': gender,
            'age': age,
            'hypertension': hypertension,
            'heart_disease': heart_disease,
            'ever_married': ever_married,
            'work_type': work_type,
            'Residence_type': residence_type,
            'avg_glucose_level': avg_glucose,
            'bmi': bmi,
            'smoking_status': smoking_status
        }])

        prob = risk_model.predict_proba(input_data)[0][1] * 100
        
        if prob < 20:
            category = "Low Risk"
            color = "#10B981"
            recommendation = "Maintain regular cardiovascular exercise and a balanced diet."
        elif prob < 50:
            category = "Moderate Risk"
            color = "#F59E0B"
            recommendation = "Schedule regular checkups, monitor blood pressure, and manage glucose levels."
        else:
            category = "High Risk"
            color = "#EF4444"
            recommendation = "Consult a neurologist or primary care physician promptly for comprehensive preventive screening."

        return jsonify({
            'success': True,
            'risk_percentage': round(prob, 2),
            'category': category,
            'color': color,
            'recommendation': recommendation
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = 5000
    print("\n=======================================================")
    print(f"  Medical AI Platform running on http://localhost:{port}")
    print("=======================================================\n")
    app.run(host='0.0.0.0', port=port, debug=False)

