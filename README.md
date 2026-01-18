# Fake News and Deepfake Detection System

This project implements a system to detect fake news using NLP (BERT/RoBERTa) and deepfakes in videos using CNN models.

## Tech Stack
- HuggingFace Transformers
- OpenCV
- Flask
- Streamlit
- TensorFlow
- PyTorch

## Installation
1. Install dependencies: `pip install -r requirements.txt`

## Usage
- Run Flask API: `python app.py`
- Run Streamlit UI: `streamlit run streamlit_app.py`

## Training
- Train fake news model: `python train_fake_news.py` (requires dataset)
- Train deepfake model: `python train_deepfake.py` (requires dataset)

## API Endpoints
- POST /predict_text: JSON with 'text' field
- POST /predict_video: Form with 'video' file
