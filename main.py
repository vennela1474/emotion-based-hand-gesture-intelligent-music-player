import cv2
import threading
import time
import sys

from modules.emotion import detect_emotion, apply_emotion_playlist
from modules.gestures import start_gesture_control  # make sure gestures.py has this function

# Shared state
current_emotion = None
running = True

def emotion_loop():
    """Detect emotions every 5 seconds."""
    global current_emotion, running
    while running:
        emotion = detect_emotion()
        if emotion and emotion != current_emotion:
            current_emotion = emotion
            apply_emotion_playlist(emotion)
        for _ in range(5):  # check every 1 sec if stopped
            if not running:
                break
            time.sleep(1)

def gesture_loop():
    """Run gesture detection every 3 seconds."""
    global running
    while running:
        start_gesture_control()  # should not block forever
        for _ in range(3):  # check every 1 sec if stopped
            if not running:
                break
            time.sleep(1)

if __name__ == "__main__":
    print("📷 Starting emotion + gesture detection (ESC to quit)...")

    # Start emotion detection in background thread
    emotion_thread = threading.Thread(target=emotion_loop, daemon=True)
    emotion_thread.start()

    # Start gesture detection in background thread
    gesture_thread = threading.Thread(target=gesture_loop, daemon=True)
    gesture_thread.start()

    # Wait for ESC to stop everything
    while True:
        if cv2.waitKey(1) & 0xFF == 27:  # ESC key
            print("🛑 Escape pressed. Stopping...")
            running = False
            break

    emotion_thread.join()
    gesture_thread.join()
    cv2.destroyAllWindows()
    sys.exit(0)
