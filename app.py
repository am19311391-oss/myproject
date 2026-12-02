from gevent import monkey
monkey.patch_all()

import os
import urllib.request
from flask import Flask, render_template_string, Response
from flask_socketio import SocketIO, send

app = Flask(__name__)
app.config['SECRET_KEY'] = 'railway_secret_key'

socketio = SocketIO(app, async_mode='gevent', cors_allowed_origins="*")

# دانلود خودکار فایل سالم Socket.IO توسط خود سرور پایتون
SOCKET_JS_URL = "https://cloudflare.com"
SOCKET_JS_CODE = urllib.request.urlopen(SOCKET_JS_URL).read().decode('utf-8')

@app.route('/sio-client.js')
def serve_sio_js():
    return Response(SOCKET_JS_CODE, mimetype='application/javascript')

HTML_PAGE = """
<!DOCTYPE html>
<html dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>تست WebSocket واقعی در Railway</title>
    <script src="/sio-client.js"></script>
    <style>
        body { font-family: Tahoma, sans-serif; padding: 20px; }
        #status { font-weight: bold; color: orange; }
    </style>
</head>
<body>
    <h2>تست ارتباط زنده (WebSocket واقعی)</h2>
    <p>وضعیت اتصال: <span id="status">در حال اتصال...</span></p>
    <input type="text" id="msg" placeholder="پیام خود را بنویسید...">
    <button onclick="sendMsg()">ارسال</button>
    <ul id="messages"></ul>

    <script>
        var socket = io({
            transports: ['websocket', 'polling']
        });

        socket.on('connect', function() {
            var transport = socket.io.engine.transport.name;
            document.getElementById('status').innerText = "متصل شد! (پروتکل: " + transport + ")";
            document.getElementById('status').style.color = "green";
        });

        socket.on('connect_error', function(err) {
            document.getElementById('status').innerText = "خطا در اتصال: " + err.message;
            document.getElementById('status').style.color = "red";
        });

        socket.on('message', function(msg) {
            var li = document.createElement("li");
            li.innerText = msg;
            document.getElementById("messages").appendChild(li);
        });

        function sendMsg() {
            var input = document.getElementById('msg');
            if(input.value.trim() !== "") {
                socket.send(input.value);
                input.value = '';
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@socketio.on('message')
def handle_message(msg):
    send("کاربر: " + msg, broadcast=True)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    socketio.run(app, host='0.0.0.0', port=port)
