from ultralytics import YOLO
import cv2
import os

model = YOLO('yolov8n.pt')


def process_image(image_path):

    img = cv2.imread(image_path)

    results = model(img)

    vehicle_count = 0

    car_count = 0
    motorcycle_count = 0
    bus_count = 0
    truck_count = 0

    for result in results:

        boxes = result.boxes

        for box in boxes:

            cls = int(box.cls[0])

            label = model.names[cls]

            confidence = float(box.conf[0])

            if confidence < 0.25:
                continue

            if label in ['car', 'motorcycle', 'bus', 'truck']:

                vehicle_count += 1

                if label == 'car':
                    car_count += 1

                elif label == 'motorcycle':
                    motorcycle_count += 1

                elif label == 'bus':
                    bus_count += 1

                elif label == 'truck':
                    truck_count += 1

                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0]
                )

                cv2.rectangle(
                    img,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    img,
                    f'{label} {confidence:.2f}',
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0,255,0),
                    2
                )

    filename = os.path.basename(image_path)

    result_path = os.path.join(
        'static/results',
        filename
    )

    cv2.imwrite(result_path, img)

    if vehicle_count <= 10:

        traffic_status = 'LOW TRAFFIC'

    elif vehicle_count <= 25:

        traffic_status = 'MEDIUM TRAFFIC'

    else:

        traffic_status = 'HEAVY TRAFFIC'

    return (
        filename,
        vehicle_count,
        car_count,
        motorcycle_count,
        bus_count,
        truck_count,
        traffic_status
    )