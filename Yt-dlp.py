from flask import Flask, render_template
from flask_socketio import SocketIO
import yt_dlp
import subprocess
import threading

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Link video mặc định (bạn có thể thay đổi link này)
YOUTUBE_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

def stream_video():
    ydl_opts = {'format': 'best[height<=480]', 'quiet': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(YOUTUBE_URL, download=False)
        stream_url = info['url']

    command = [
        'ffmpeg', '-i', stream_url,
        '-f', 'mjpeg',
        '-vf', 'scale=320:240',
        '-r', '15',
        '-q:v', '5',
        'pipe:1'
    ]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, bufsize=10**6)

    while True:
        frame = process.stdout.read(8192)
        if not frame: break
        socketio.emit('video_frame', frame)

@socketio.on('connect')
def handle_connect():
    print("ESP32 đã kết nối!")
    threading.Thread(target=stream_video, daemon=True).start()

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)
