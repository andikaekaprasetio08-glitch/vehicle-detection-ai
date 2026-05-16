from ultralytics import YOLO
import cv2

model = YOLO('yolov8n.pt')


def generate_frames():

    camera_url = 'http://192.168.1.3:8080/video'

    cap = cv2.VideoCapture(camera_url)

    while True:

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.resize(
            frame,
            (640, 360)
        )

        results = model(
              frame,
              imgsz=320
        )

        annotated_frame = results[0].plot()

        ret, buffer = cv2.imencode(
            '.jpg',
            annotated_frame
        )

        frame = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            frame +
            b'\r\n'
        )