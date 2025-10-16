# Hand Gesture Controlled Servo System

This project uses **MediaPipe** and **OpenCV** to detect hand gestures in real-time and control **servo motors** on a Raspberry Pi to mimic finger movements. Each finger is mapped to a servo, allowing the creation of a robotic hand that mirrors your hand gestures.

---

## Features

- Real-time finger detection using a webcam.
- Servo control via Raspberry Pi GPIO pins using `pigpio`.
- Thumb and middle finger have special servo mappings.
- Visualization of detected hand landmarks with OpenCV.

---

## Hardware Requirements

- Raspberry Pi (any model with GPIO access)
- 5 Servo motors (one for each finger)
- USB Camera or Pi Camera
- Jumper wires and external power supply for servos

---

## Software Requirements

- Python 3.x
- Python Libraries:
  ```bash
  pip install opencv-python mediapipe pigpio
Pigpio daemon:

```bash
sudo pigpiod
```
GPIO Configuration
### GPIO Configuration and Servo Pulse Widths

| Finger  | GPIO Pin | Servo Open (µs) | Servo Closed (µs) |
|---------|----------|-----------------|------------------|
| Thumb   | 17       | 500             | 1500             |
| Index   | 18       | 500             | 2000             |
| Middle  | 27       | 500             | 2000             |
| Ring    | 22       | 500             | 2000             |
| Pinky   | 23       | 500             | 2000             |


### Servo Pulse Widths

SERVO_OPEN = 500 µs (0°)

SERVO_CLOSED = 2000 µs (180°)

Thumb special range: 500 µs → 1500 µs

## Usage

Start the pigpio daemon:

```bash
sudo pigpiod
```
Run the Python script:

```bash
python hand_servo_control.py
```
Show your hand in front of the camera. Servos will move based on detected finger states.

Press ESC to exit the program.

## Finger Detection Logic
Thumb: Detected via x-coordinate comparison.

Other fingers: Detected via y-coordinate comparison.

If no hand is detected, all fingers default to UP.

## Servo Mapping
UP → Servo moves to SERVO_OPEN (extended)

DOWN → Servo moves to SERVO_CLOSED (curled)

Middle finger and Thumb are flipped for mechanical alignment.

## Cleanup
Stops video capture and closes OpenCV windows.

Sets all servo PWM signals to 0.

Stops pigpio connection.

## Notes
Servo pulse widths may require tuning for your specific hardware.

Ensure good lighting and clear camera view for accurate hand detection.

Designed for right-hand detection; adjustments needed for left-hand use.

## Creator

**Created By:** Lav Kalsi  

---

## License

This project is licensed under the **MIT License**.  
You are free to use, modify, and distribute this project under the terms of the MIT License.

