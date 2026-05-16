from ultralytics import YOLO
import cv2
import os
import imageio

from database import save_to_database

model = YOLO('yolov8n.pt')


def process_video(video_path):

    cap = cv2.VideoCapture(video_path)

    filename = os.path.basename(video_path)

    output_path = os.path.join(
        'static/video_results',
        filename
    )

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps == 0:
        fps = 25

    counted_ids = set()

    previous_positions = {}

    vehicle_pass_count = 0

    car_count = 0
    motorcycle_count = 0
    bus_count = 0
    truck_count = 0

    writer = imageio.get_writer(
        output_path,
        fps=fps
    )

    line_y = 150

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        results = model.track(
            frame,
            persist=True
        )

        for result in results:

            boxes = result.boxes

            for box in boxes:

                cls = int(box.cls[0])

                label = model.names[cls]

                confidence = float(box.conf[0])

                if confidence < 0.5:
                    continue

                if label in ['car', 'motorcycle', 'bus', 'truck']:

                    track_id = int(box.id[0]) if box.id is not None else 0

                    x1, y1, x2, y2 = map(
                        int,
                        box.xyxy[0]
                    )

                    center_x = int((x1 + x2) / 2)
                    center_y = int((y1 + y2) / 2)

                    speed = 0

                    if track_id in previous_positions:

                        prev_x, prev_y = previous_positions[track_id]

                        distance = (
                            (center_x - prev_x) ** 2 +
                            (center_y - prev_y) ** 2
                        ) ** 0.5

                        speed = int(distance * 0.5)

                    previous_positions[track_id] = (
                        center_x,
                        center_y
                    )

                    if center_y > line_y:

                        if track_id not in counted_ids:

                            counted_ids.add(track_id)

                            vehicle_pass_count += 1

                            if label == 'car':
                                car_count += 1

                            elif label == 'motorcycle':
                                motorcycle_count += 1

                            elif label == 'bus':
                                bus_count += 1

                            elif label == 'truck':
                                truck_count += 1

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                    cv2.putText(
                        frame,
                        f'{label.upper()} ID:{track_id} {speed} km/h',
                        (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2
                    )

        cv2.line(
            frame,
            (0, line_y),
            (frame.shape[1], line_y),
            (0, 0, 255),
            3
        )

        cv2.putText(
            frame,
            f'PASSED VEHICLES: {vehicle_pass_count}',
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255),
            3
        )

        annotated_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        writer.append_data(annotated_frame)

    cap.release()

    writer.close()

    if vehicle_pass_count <= 10:

        traffic_status = 'LOW TRAFFIC'

    elif vehicle_pass_count <= 25:

        traffic_status = 'MEDIUM TRAFFIC'

    else:

        traffic_status = 'HEAVY TRAFFIC'

    save_to_database(
        vehicle_pass_count,
        car_count,
        motorcycle_count,
        bus_count,
        truck_count,
        traffic_status,
        'VIDEO'
    )

    return filename