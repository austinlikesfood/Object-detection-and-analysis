"""
Live hand and finger tracking with your laptop camera.

Uses OpenCV for the camera and drawing, and Google's MediaPipe
Hand Landmarker to find 21 points on each hand.

Install:  pip install opencv-python mediapipe
Run:      python hand_tracker.py

The first run downloads the hand model (~8 MB) next to this file.

Keys:  Q or ESC = quit    L = toggle landmark numbers
"""

import os
import sys
import time
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python import vision

# ---------------------------------------------------------------- settings
CAMERA_INDEX = 0          # 0 = built-in laptop camera; try 1 if it doesn't open
MAX_HANDS = 2
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/latest/hand_landmarker.task")
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")

# MediaPipe landmark indices
WRIST = 0
FINGERS = {
    #          (tip, joint below tip, knuckle)
    "Thumb":  (4, 3, 2),
    "Index":  (8, 6, 5),
    "Middle": (12, 10, 9),
    "Ring":   (16, 14, 13),
    "Pinky":  (20, 18, 17),
}
CONNECTIONS = [(c.start, c.end) for c in vision.HandLandmarksConnections.HAND_CONNECTIONS]

# BGR colors
HAND_COLORS = {"Left": (255, 160, 60), "Right": (60, 200, 255)}
TIP_UP = (80, 230, 80)
TIP_DOWN = (90, 90, 230)
WHITE = (255, 255, 255)


# ---------------------------------------------------------------- helpers
def ensure_model():
    if os.path.exists(MODEL_PATH):
        return
    print("Downloading hand model (one time only)...")
    try:
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    except Exception as e:
        sys.exit(f"Could not download the model: {e}\n"
                 f"Download it manually from:\n  {MODEL_URL}\n"
                 f"and save it as:\n  {MODEL_PATH}")
    print("Done.")


def dist2(a, b):
    return (a.x - b.x) ** 2 + (a.y - b.y) ** 2


def fingers_up(landmarks):
    """Return {finger_name: True/False} for one hand.

    A finger counts as 'up' when its tip is farther from the wrist than the
    joint below it. Using distances instead of up/down means it still works
    when the hand is tilted or sideways.
    """
    wrist = landmarks[WRIST]
    result = {}
    for name, (tip, joint, knuckle) in FINGERS.items():
        if name == "Thumb":
            # The thumb folds sideways, so compare against the pinky knuckle.
            ref = landmarks[17]
            result[name] = dist2(landmarks[tip], ref) > dist2(landmarks[joint], ref) * 1.1
        else:
            result[name] = dist2(landmarks[tip], wrist) > dist2(landmarks[joint], wrist)
    return result


def draw_hand(frame, landmarks, label, show_numbers):
    h, w = frame.shape[:2]
    pts = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]
    color = HAND_COLORS.get(label, WHITE)

    # skeleton
    for a, b in CONNECTIONS:
        cv2.line(frame, pts[a], pts[b], color, 2, cv2.LINE_AA)
    # joints
    for i, p in enumerate(pts):
        cv2.circle(frame, p, 4, WHITE, -1, cv2.LINE_AA)
        if show_numbers:
            cv2.putText(frame, str(i), (p[0] + 5, p[1] - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.35, WHITE, 1, cv2.LINE_AA)

    # fingertips: green = up, red = down
    state = fingers_up(landmarks)
    for name, (tip, _, _) in FINGERS.items():
        up = state[name]
        cv2.circle(frame, pts[tip], 9, TIP_UP if up else TIP_DOWN, -1, cv2.LINE_AA)
        if up:
            cv2.putText(frame, name, (pts[tip][0] - 20, pts[tip][1] - 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, TIP_UP, 1, cv2.LINE_AA)

    # label above the wrist: "Right hand: 3 fingers"
    count = sum(state.values())
    text = f"{label} hand: {count} finger{'s' if count != 1 else ''}"
    x, y = pts[WRIST]
    cv2.putText(frame, text, (x - 70, y + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(frame, text, (x - 70, y + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2, cv2.LINE_AA)
    return count


# ---------------------------------------------------------------- main
def main():
    ensure_model()

    options = vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=MAX_HANDS,
        min_hand_detection_confidence=0.5,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5,
    )

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        sys.exit("Could not open the camera. Close other apps using it, "
                 "check camera permissions, or change CAMERA_INDEX.")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    show_numbers = False
    start = time.monotonic()
    last_ts = -1
    fps, prev = 0.0, time.monotonic()

    with vision.HandLandmarker.create_from_options(options) as detector:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("Camera stopped sending frames.")
                break

            # Mirror so it feels like a mirror. MediaPipe expects mirrored
            # selfie images, so Left/Right labels come out correct this way.
            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

            # Timestamps must strictly increase in VIDEO mode
            ts = int((time.monotonic() - start) * 1000)
            ts = max(ts, last_ts + 1)
            last_ts = ts
            result = detector.detect_for_video(mp_image, ts)

            total = 0
            for landmarks, handed in zip(result.hand_landmarks, result.handedness):
                label = handed[0].category_name  # "Left" or "Right"
                total += draw_hand(frame, landmarks, label, show_numbers)

            # HUD
            now = time.monotonic()
            fps = 0.9 * fps + 0.1 * (1.0 / max(now - prev, 1e-6))
            prev = now
            hud = f"Hands: {len(result.hand_landmarks)}   Fingers up: {total}   FPS: {fps:.0f}"
            cv2.rectangle(frame, (0, 0), (frame.shape[1], 36), (0, 0, 0), -1)
            cv2.putText(frame, hud, (12, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 2, cv2.LINE_AA)
            cv2.putText(frame, "Q = quit   L = landmark numbers", (frame.shape[1] - 330, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (180, 180, 180), 1, cv2.LINE_AA)

            cv2.imshow("Hand Tracker", frame)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
            if key == ord("l"):
                show_numbers = not show_numbers

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
