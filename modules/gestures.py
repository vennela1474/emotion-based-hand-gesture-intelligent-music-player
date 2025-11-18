import cv2
import mediapipe as mp
import os
import pygame
import time

# ------------------ INIT PYGAME ------------------
pygame.mixer.init()

# ------------------ PATHS ------------------
# Automatically locate the "data/music" folder no matter where this script runs from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # directory of gestures.py
BASE_MUSIC_FOLDER = os.path.join(BASE_DIR, "..", "data", "music")
BASE_MUSIC_FOLDER = os.path.normpath(BASE_MUSIC_FOLDER)

if not os.path.exists(BASE_MUSIC_FOLDER):
    print(f"❌ Music folder not found at: {BASE_MUSIC_FOLDER}")
    exit()
else:
    print(f"✅ Music folder found at: {BASE_MUSIC_FOLDER}")

# Load normal songs (outside emotion folders)
normal_songs = [os.path.join(BASE_MUSIC_FOLDER, f) for f in os.listdir(BASE_MUSIC_FOLDER) if f.endswith(".mp3")]
if not normal_songs:
    print("❌ No normal songs found in 'data/music/'")
    exit()

# Emotion folders
EMOTIONS = ["happy", "sad", "angry", "fear", "neutral", "surprise", "disgust"]
emotion_songs = {}
for emo in EMOTIONS:
    folder = os.path.join(BASE_MUSIC_FOLDER, emo)
    if os.path.exists(folder):
        emotion_songs[emo] = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".mp3")]
    else:
        emotion_songs[emo] = []

# ------------------ STATE VARIABLES ------------------
current_songs = normal_songs.copy()
current_index = 0
pygame.mixer.music.load(current_songs[current_index])
pygame.mixer.music.play()

paused = False
volume = 0.5
pygame.mixer.music.set_volume(volume)
menu_open = False

last_gesture_time = 0
gesture_cooldown = 1.5  # seconds

# ------------------ MEDIAPIPE SETUP ------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# ------------------ MUSIC CONTROL FUNCTIONS ------------------
def play_next():
    global current_index
    current_index = (current_index + 1) % len(current_songs)
    pygame.mixer.music.load(current_songs[current_index])
    pygame.mixer.music.play()
    print(f"⏭ Next: {os.path.basename(current_songs[current_index])}")

def play_prev():
    global current_index
    current_index = (current_index - 1) % len(current_songs)
    pygame.mixer.music.load(current_songs[current_index])
    pygame.mixer.music.play()
    print(f"⏮ Previous: {os.path.basename(current_songs[current_index])}")

def toggle_pause():
    global paused
    if paused:
        pygame.mixer.music.unpause()
        print("▶ Resumed")
    else:
        pygame.mixer.music.pause()
        print("⏸ Paused")
    paused = not paused

def volume_up():
    global volume
    if volume < 1.0:
        volume = min(1.0, volume + 0.1)
        pygame.mixer.music.set_volume(volume)
        print(f"🔊 Volume: {round(volume,2)}")

def volume_down():
    global volume
    if volume > 0.0:
        volume = max(0.0, volume - 0.1)
        pygame.mixer.music.set_volume(volume)
        print(f"🔉 Volume: {round(volume,2)}")

def switch_to_emotion(emo):
    global current_songs, current_index
    if emo in emotion_songs and emotion_songs[emo]:
        current_songs = emotion_songs[emo]
        current_index = 0
        pygame.mixer.music.load(current_songs[current_index])
        pygame.mixer.music.play()
        print(f"🎵 Emotion Selected: {emo}")
    else:
        print(f"❌ No songs found for emotion: {emo}")

# ------------------ GESTURE DETECTION ------------------
def detect_gesture(hand_landmarks):
    fingers = []

    # Thumb
    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    thumb_ip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_IP]
    thumb_up = thumb_tip.y < thumb_ip.y
    thumb_down = thumb_tip.y > thumb_ip.y

    # Other fingers
    for tip_id in [mp_hands.HandLandmark.INDEX_FINGER_TIP,
                   mp_hands.HandLandmark.MIDDLE_FINGER_TIP,
                   mp_hands.HandLandmark.RING_FINGER_TIP,
                   mp_hands.HandLandmark.PINKY_TIP]:
        fingers.append(hand_landmarks.landmark[tip_id].y < hand_landmarks.landmark[tip_id - 2].y)

    # ------------------ MENU TOGGLE ------------------
    if sum(fingers) == 0:  # Closed fist
        return "menu_toggle"

    # ------------------ NORMAL CONTROLS ------------------
    if not menu_open:
        if fingers == [True, False, False, False]:
            return "pause"
        elif fingers[0:2] == [True, True] and fingers[2:] == [False, False]:
            return "next"
        elif fingers[0:3] == [True, True, True, False]:
            return "prev"
        elif thumb_up:
            return "vol_up"
        elif thumb_down:
            return "vol_down"

    # ------------------ MENU SELECTION ------------------
    if menu_open:
        if fingers == [True, False, False, False]:
            return "emo1"
        elif fingers == [True, True, False, False]:
            return "emo2"
        elif fingers == [True, True, True, False]:
            return "emo3"
        elif fingers == [True, True, True, True]:
            return "emo4"
        elif fingers == [True, False, True, True]:
            return "emo5"
        elif fingers == [False, True, True, True]:
            return "emo6"
        elif fingers == [False, True, True, False]:
            return "emo7"

    return None

# ------------------ CAMERA ------------------
cap = cv2.VideoCapture(0)
font = cv2.FONT_HERSHEY_SIMPLEX

print("\n✅ Gesture Music Player Started")
print("👉 Gestures:")
print(" Index Finger = Pause/Play")
print(" Two Fingers = Next Song")
print(" Three Fingers = Previous Song")
print(" Thumb Up = Volume Up")
print(" Thumb Down = Volume Down")
print(" Closed Fist = Toggle Emotion Menu")
print(" Menu Open = Use 7 special gestures to select folder\n")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            gesture = detect_gesture(hand_landmarks)

            if gesture and (time.time() - last_gesture_time > gesture_cooldown):
                last_gesture_time = time.time()
                if gesture == "pause":
                    toggle_pause()
                elif gesture == "next":
                    play_next()
                elif gesture == "prev":
                    play_prev()
                elif gesture == "vol_up":
                    volume_up()
                elif gesture == "vol_down":
                    volume_down()
                elif gesture == "menu_toggle":
                    menu_open = not menu_open
                    print("🟢 Emotion Menu:", "Opened" if menu_open else "Closed")
                elif gesture.startswith("emo") and menu_open:
                    index = int(gesture[-1]) - 1
                    if 0 <= index < len(EMOTIONS):
                        switch_to_emotion(EMOTIONS[index])
                        menu_open = False

    # Display emotion menu
    if menu_open:
        y0, dy = 50, 30
        for i, emo in enumerate(EMOTIONS):
            y = y0 + i * dy
            cv2.putText(frame, f"{i+1}. {emo}", (10, y), font, 0.8, (0, 255, 0), 2)

    cv2.imshow("Gesture Music Player", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
        break

cap.release()
cv2.destroyAllWindows()
pygame.mixer.music.stop()
