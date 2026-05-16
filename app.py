from flask import Flask, render_template, request, Response, send_file
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
import os
import pandas as pd

from detector import process_image
from video_detector import process_video
from camera_detector import generate_frames
from database import (
    init_db,
    save_to_database,
    get_all_traffic_data,
    get_daily_report,
    get_excel_data
)

app = Flask(__name__)

init_db()

analytics_data = {
    'vehicle_count': 0,
    'car_count': 0,
    'motorcycle_count': 0,
    'bus_count': 0,
    'truck_count': 0,
    'traffic_status': 'NO DATA'
}

UPLOAD_FOLDER = 'static/uploads'
RESULT_FOLDER = 'static/results'

VIDEO_FOLDER = 'static/videos'
VIDEO_RESULT_FOLDER = 'static/video_results'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULT_FOLDER'] = RESULT_FOLDER

app.config['VIDEO_FOLDER'] = VIDEO_FOLDER
app.config['VIDEO_RESULT_FOLDER'] = VIDEO_RESULT_FOLDER


@app.route('/', methods=['GET', 'POST'])
def home():

    global analytics_data

    filename = None
    result_filename = None

    vehicle_count = 0

    car_count = 0
    motorcycle_count = 0
    bus_count = 0
    truck_count = 0

    traffic_status = ''

    if request.method == 'POST':

        file = request.files['image']

        if file:

            filename = file.filename

            filepath = os.path.join(
                app.config['UPLOAD_FOLDER'],
                filename
            )

            file.save(filepath)

            (
                result_filename,
                vehicle_count,
                car_count,
                motorcycle_count,
                bus_count,
                truck_count,
                traffic_status
            ) = process_image(filepath)

            analytics_data = {
                'vehicle_count': vehicle_count,
                'car_count': car_count,
                'motorcycle_count': motorcycle_count,
                'bus_count': bus_count,
                'truck_count': truck_count,
                'traffic_status': traffic_status
            }

            save_to_database(
                 vehicle_count,
                 car_count,
                 motorcycle_count,
                 bus_count,
                 truck_count,
                 traffic_status,
                 'IMAGE'
             )

    return render_template(
        'index.html',
        filename=filename,
        result_filename=result_filename,
        vehicle_count=vehicle_count,
        car_count=car_count,
        motorcycle_count=motorcycle_count,
        bus_count=bus_count,
        truck_count=truck_count,
        traffic_status=traffic_status
    )


@app.route('/video', methods=['GET', 'POST'])
def video_detection():

    result_video = None

    if request.method == 'POST':

        video = request.files['video']

        if video:

            video_path = os.path.join(
                app.config['VIDEO_FOLDER'],
                video.filename
            )

            video.save(video_path)

            result_video = process_video(video_path)

            return render_template(
                'video.html',
                result_video=result_video
            )

    return render_template('video.html')


@app.route('/live_camera')
def live_camera():

    return render_template('camera.html')


@app.route('/video_feed')
def video_feed():

    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/analytics')
def analytics():

    history_data = get_all_traffic_data()
    daily_report = get_daily_report()

    return render_template(
        'analytics.html',
        analytics=analytics_data,
        history_data=history_data,
        daily_report=daily_report
    )

@app.route('/export_excel')
def export_excel():

    data = get_excel_data()

    df = pd.DataFrame(data, columns=[

        'ID',
        'Total Vehicles',
        'Cars',
        'Motorcycles',
        'Bus',
        'Truck',
        'Traffic Status',
        'Source',
        'Created At'

    ])

    excel_file = 'traffic_report.xlsx'

    df.to_excel(
        excel_file,
        index=False
    )

    return send_file(
        excel_file,
        as_attachment=True
    )

@app.route('/export_pdf')
def export_pdf():

    data = get_excel_data()

    pdf_file = 'traffic_report.pdf'

    doc = SimpleDocTemplate(
        pdf_file,
        pagesize=letter
    )

    elements = []

    styles = getSampleStyleSheet()

    title = Paragraph(
        "Traffic Analytics Report",
        styles['Title']
    )

    elements.append(title)

    elements.append(Spacer(1, 20))

    table_data = [[
        'ID',
        'Vehicles',
        'Cars',
        'Motorcycles',
        'Bus',
        'Truck',
        'Status',
        'Source',
        'Created At'
    ]]

    for row in data:

        table_data.append([
            str(row[0]),
            str(row[1]),
            str(row[2]),
            str(row[3]),
            str(row[4]),
            str(row[5]),
            str(row[6]),
            str(row[7]),
            str(row[8])
        ])

    table = Table(table_data)

    table.setStyle(TableStyle([

        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),

        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

        ('GRID', (0, 0), (-1, -1), 1, colors.black),

        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),

        ('BACKGROUND', (0, 1), (-1, -1), colors.beige)

    ]))

    elements.append(table)

    doc.build(elements)

    return send_file(
        pdf_file,
        as_attachment=True
    )

if __name__ == '__main__':
    app.run(debug=True)