from flask import Flask, request, jsonify
from src.fake_news_detector import FakeNewsDetector
from src.deepfake_detector import DeepfakeDetector
import os

app = Flask(__name__)
fake_detector = FakeNewsDetector()
deepfake_detector = DeepfakeDetector()

@app.route('/predict_text', methods=['POST'])
def predict_text():
    data = request.json
    text = data.get('text', '')
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    label, score = fake_detector.predict(text)
    return jsonify({'prediction': label, 'confidence': score})

@app.route('/predict_video', methods=['POST'])
def predict_video():
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400
    video = request.files['video']
    video_path = os.path.join('temp', video.filename)
    os.makedirs('temp', exist_ok=True)
    video.save(video_path)
    label, score = deepfake_detector.predict_video(video_path)
    os.remove(video_path)
    return jsonify({'prediction': label, 'confidence': score})

if __name__ == '__main__':
    app.run(debug=True)
