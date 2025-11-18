import cv2
from fer import FER
import time
import os
import random
import pygame
from collections import deque, defaultdict

# ------------------ INIT PYGAME ------------------
pygame.mixer.init()

# ------------------ PATH FIX ------------------
# Automatically locate "data/music" relative to this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MUSIC_DIR = os.path.join(BASE_DIR, "..", "data", "music")
MUSIC_DIR = os.path.normpath(MUSIC_DIR)

if not os.path.exists(MUSIC_DIR):
    print(f"❌ Music folder not found at: {MUSIC_DIR}")
    exit()
else:
    print(f"✅ Music folder found at: {MUSIC_DIR}")

# ------------------ FUNCTION: PLAY SONG ------------------
def play_song_for_emotion(emotion, music_dir=MUSIC_DIR):
    emotion_folder = os.path.join(music_dir, emotion.lower())
    emotion_folder = os.path.normpath(emotion_folder)

    if not os.path.exists(emotion_folder):
        print(f"⚠️ No folder found for emotion: {emotion}")
        return

    songs = [f for f in os.listdir(emotion_folder) if f.endswith((".mp3", ".wav"))]
    if not songs:
        print(f"⚠️ No songs found in folder: {emotion_folder}")
        return

    song_path = os.path.join(emotion_folder, random.choice(songs))
    print(f"🎵 Playing {song_path} for detected emotion: {emotion}")

    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()

    pygame.mixer.music.load(song_path)
    pygame.mixer.music.play()

# ------------------ FUNCTION: DETECT EMOTION ------------------
def detect_emotion(skip_frames=2, resize_factor=0.5):
    detector = FER(mtcnn=False)
    cap = cv2.VideoCapture(0)

    last_emotion = None
    frame_buffer = deque(maxlen=20)
    last_time = time.time()
    face_detected_in_window = False
    frame_count = 0

    print("\n✅ Emotion detection started!")
    print("Press 'q' to quit.\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Camera read failed.")
            break

        small_frame = cv2.resize(frame, (0, 0), fx=resize_factor, fy=resize_factor)

        if frame_count % skip_frames == 0:
            result = detector.detect_emotions(small_frame)
            if result:
                emotions = result[0]["emotions"]
                frame_buffer.append(emotions)
                face_detected_in_window = True

        frame_count += 1

        # Evaluate every 5 seconds
        if time.time() - last_time > 5 and frame_buffer:
            if face_detected_in_window:
                avg_scores = defaultdict(float)
                for emo_dict in frame_buffer:
                    for emo, score in emo_dict.items():
                        avg_scores[emo] += score
                for emo in avg_scores:
                    avg_scores[emo] /= len(frame_buffer)

                majority_emotion, majority_score = max(avg_scores.items(), key=lambda item: item[1])

                if majority_emotion != last_emotion and majority_score >= 0.3:
                    last_emotion = majority_emotion
                    print(f"😀 Detected Emotion: {majority_emotion} (score: {majority_score:.2f})")
                    play_song_for_emotion(majority_emotion)

            frame_buffer.clear()
            last_time = time.time()
            face_detected_in_window = False

        cv2.imshow("Emotion Detection", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("⏹️ Exiting emotion detection.")
            break

    cap.release()
    cv2.destroyAllWindows()
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
    return last_emotion

# ------------------ MAIN ------------------
if __name__ == "__main__":
    detect_emotion()
