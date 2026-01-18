import cv2
import os

def extract_frames(video_path, output_dir, frame_rate=1):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    cap = cv2.VideoCapture(video_path)
    count = 0
    success = True
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = int(fps / frame_rate)
    while success:
        success, image = cap.read()
        if count % frame_interval == 0 and success:
            cv2.imwrite(os.path.join(output_dir, f"frame_{count}.jpg"), image)
        count += 1
    cap.release()
    print(f"Extracted {count // frame_interval} frames")
