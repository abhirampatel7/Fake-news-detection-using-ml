import cv2
import numpy as np
from keras.models import Sequential
from keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Input
from keras.preprocessing.image import img_to_array

class DeepfakeDetector:
    def __init__(self):
        self.model = self.build_model()
        # Load pre-trained weights if available, else random
        # self.model.load_weights('path/to/weights.h5')

    def build_model(self):
        model = Sequential([
            Input(shape=(224,224,3)),
            Conv2D(32, (3,3), activation='relu'),
            MaxPooling2D(2,2),
            Conv2D(64, (3,3), activation='relu'),
            MaxPooling2D(2,2),
            Flatten(),
            Dense(128, activation='relu'),
            Dense(1, activation='sigmoid')
        ])
        model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
        return model

    def predict_video(self, video_path):
        cap = cv2.VideoCapture(video_path)
        frames = []
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.resize(frame, (224,224))
            frame = img_to_array(frame) / 255.0
            frames.append(frame)
        cap.release()
        if not frames:
            return "Error: No frames extracted"
        frames = np.array(frames)
        predictions = self.model.predict(frames)
        avg_pred = np.mean(predictions)
        if avg_pred > 0.5:
            return "Deepfake", avg_pred
        else:
            return "Real", 1 - avg_pred
