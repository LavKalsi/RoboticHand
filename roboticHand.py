import cv2
import mediapipe as mp
import time
import pigpio

# ------------------ GPIO + pigpio SETUP ------------------
pi = pigpio.pi()
if not pi.connected:
    exit("Pigpio daemon not running. Start with: sudo pigpiod")

SERVO_PINS = {
    "Thumb": 17,
    "Index": 18,
    "Middle": 27,
    "Ring": 22,
    "Pinky": 23
}

# Servo pulse widths (µs) – tune for your servos
SERVO_OPEN = 500     # ~0 degrees
SERVO_CLOSED = 2000  # ~180 degrees

# Thumb special mapping (0° open, 90° close)
THUMB_OPEN = 500
THUMB_CLOSED = 1500

# ----------------------------------------------------------

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
cap = cv2.VideoCapture(0)

FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_NAMES = ["Thumb", "Index", "Middle", "Ring", "Pinky"]

last_report_time = time.time()
finger_states = {}

# ------------------ INITIAL DEFAULT STATE = UP ------------------
for finger, pin in SERVO_PINS.items():
    if finger == "Thumb":
        pi.set_servo_pulsewidth(pin, THUMB_OPEN)
    else:
        pi.set_servo_pulsewidth(pin, SERVO_OPEN)
# ---------------------------------------------------------------

with mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
) as hands:
    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb_frame)

            if result.multi_hand_landmarks:
                for hand_landmarks in result.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                    lm = hand_landmarks.landmark

                    # Thumb
                    if lm[FINGER_TIPS[0]].x < lm[FINGER_TIPS[0] - 1].x:
                        finger_states["Thumb"] = "UP"
                    else:
                        finger_states["Thumb"] = "DOWN"

                    # Other fingers
                    for i in range(1, 5):
                        if lm[FINGER_TIPS[i]].y < lm[FINGER_TIPS[i] - 2].y:
                            finger_states[FINGER_NAMES[i]] = "UP"
                        else:
                            finger_states[FINGER_NAMES[i]] = "DOWN"
            else:
                # No hand detected → force all UP
                for finger in FINGER_NAMES:
                    finger_states[finger] = "UP"

            # Every 2 seconds send signals
            current_time = time.time()
            if current_time - last_report_time >= 2:
                if finger_states:
                    print("Finger states:", finger_states)

                    for finger, state in finger_states.items():
                        pin = SERVO_PINS[finger]

                        if finger == "Thumb":
                            # Thumb special mapping (flipped)
                            if state == "UP":
                                pi.set_servo_pulsewidth(pin, THUMB_OPEN)
                            else:
                                pi.set_servo_pulsewidth(pin, THUMB_CLOSED)

                        elif finger == "Middle":
                            # Middle finger flipped
                            if state == "UP":
                                pi.set_servo_pulsewidth(pin, SERVO_CLOSED)
                            else:
                                pi.set_servo_pulsewidth(pin, SERVO_OPEN)

                        else:
                            # Normal mapping
                            if state == "UP":
                                pi.set_servo_pulsewidth(pin, SERVO_OPEN)
                            else:
                                pi.set_servo_pulsewidth(pin, SERVO_CLOSED)

                last_report_time = current_time

            # ------------------ PREVIEW WINDOW ------------------
            cv2.imshow("Finger Detection", frame)
            if cv2.waitKey(1) & 0xFF == 27:  # ESC key to exit
                break
            # ----------------------------------------------------

    except KeyboardInterrupt:
        print("Exiting program...")

    finally:
        cap.release()
        cv2.destroyAllWindows()
        for pin in SERVO_PINS.values():
            pi.set_servo_pulsewidth(pin, 0)  # Stop PWM
        pi.stop()
