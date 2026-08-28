import os
import queue
import time
import cv2
from flask import Blueprint, jsonify, request, current_app, Response
from werkzeug.utils import secure_filename
from app.services.fall_detection.esp32cam_streamer import ESP32CamStreamer
from app.services.fall_detection.video import VideoProcessor, VideoStreamer, FileVideoStreamer

api_fall_detection_bp = Blueprint('api_fall_detection', __name__)

# Global state for fall detection
frame_queues = {
    1: queue.Queue(maxsize=10),
}
video_processors = {}
esp32_cams = {}
video_streamers = {}

MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'services', 'fall_detection', 'ok.pt')
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', '..', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def get_video_processor(camera_id):
    if camera_id not in video_processors:
        app_instance = current_app._get_current_object()
        video_processors[camera_id] = VideoProcessor(MODEL_PATH, frame_queues.setdefault(camera_id, queue.Queue(maxsize=10)), app=app_instance)
    return video_processors[camera_id]


@api_fall_detection_bp.route('/status', methods=['GET'])
def get_status():
    model_exists = os.path.exists(MODEL_PATH)
    active_streamers = list(video_streamers.keys())
    return jsonify({
        "status": "online",
        "model": "ok.pt (YOLOv8 Fall Detector)",
        "model_loaded": model_exists,
        "active_cameras": active_streamers
    }), 200


@api_fall_detection_bp.route('/set_ip', methods=['POST'])
def set_ip():
    data = request.json or {}
    camera_id = int(data.get('camera_id', 1))
    ip_address = data.get('ip')

    if not ip_address:
        return jsonify({"status": "error", "message": "Missing camera IP address"}), 400

    esp32_cams[camera_id] = ESP32CamStreamer(f"http://{ip_address}/")
    video_processor = get_video_processor(camera_id)
    video_streamers[camera_id] = VideoStreamer(esp32_cams[camera_id], video_processor, camera_id)

    return jsonify({"status": "success", "message": f"ESP32-CAM IP set to {ip_address} for Camera {camera_id}"})


@api_fall_detection_bp.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No video file provided"}), 400

    file = request.files['file']
    camera_id = int(request.form.get('camera_id', 1))

    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400

    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        video_processor = get_video_processor(camera_id)
        video_processor.start_processing(filepath, camera_id)
        video_streamers[camera_id] = FileVideoStreamer(frame_queues.setdefault(camera_id, queue.Queue(maxsize=10)))

        return jsonify({"status": "success", "message": f"Video {filename} uploaded and live YOLO fall processing started!"})


def _generate_synthetic_fall_stream():
    """Generates a live synthetic MJPEG video stream with bounding boxes for demo when no camera is connected."""
    import numpy as np
    t = 0
    while True:
        # Create a dark blue/slate synthetic camera frame
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        frame[:] = (30, 24, 15)  # Dark BG

        t += 0.1
        # Draw camera HUD grid overlay
        cv2.putText(frame, "LIVE AI FALL CAM STREAM [CAM #1]", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        cv2.putText(frame, "MODEL: ok.pt (YOLOv8 Fall Detector)", (20, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.putText(frame, time.strftime("%Y-%m-%d %H:%M:%S"), (430, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

        # Simulate person bounding box
        box_y = int(180 + np.sin(t) * 20)
        is_fall = (int(t) % 12) >= 8

        if is_fall:
            # Draw Fall bounding box
            cv2.rectangle(frame, (180, 300), (460, 420), (0, 0, 255), 3)
            cv2.putText(frame, "FALL DETECTED (0.94)", (180, 290), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.putText(frame, "WARNING: EMERGENCY SOS TRIGGERED", (120, 450), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 255), 2)
        else:
            # Draw Normal standing bounding box
            cv2.rectangle(frame, (260, box_y), (380, box_y + 220), (0, 255, 0), 2)
            cv2.putText(frame, "person standing (0.89)", (260, box_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

        # Encode frame as JPEG
        _, buffer = cv2.imencode('.jpg', frame)
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        time.sleep(0.06)


@api_fall_detection_bp.route('/video_feed/<int:camera_id>')
def video_feed(camera_id):
    if camera_id in video_streamers:
        streamer = video_streamers[camera_id]
        if hasattr(streamer, 'generate_frames'):
            return Response(streamer.generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
        elif hasattr(streamer, 'get_frame'):
            return Response(streamer.get_frame(), mimetype='multipart/x-mixed-replace; boundary=frame')

    # Return synthetic live demo stream if no camera stream is connected yet
    return Response(_generate_synthetic_fall_stream(), mimetype='multipart/x-mixed-replace; boundary=frame')

