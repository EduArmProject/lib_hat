import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from can_protocol import encode
from test_can import get_history, listen, log, open_bus, send

PORT = 8000
PAGE = Path(__file__).parent / "index.html"

bus = None


def build_message(form):
    action = form["action"]
    motor = None if form["motor"] == "all" else int(form["motor"])

    if action == "stop":
        return encode.stop(motor)
    if action == "activate":
        return encode.activate(motor)
    if action == "desactivate":
        return encode.desactivate(motor)
    if action == "led":
        return encode.led(form["color"], motor)

    speed = float(form["speed"])

    if action == "homing":
        return encode.homing(motor, form["mode"], form["direction"], speed)

    if action == "movement":
        angle = float(form["angle"])
        imax = int(form["imax"])
        if motor is not None:
            return encode.move(motor, angle, speed, imax)
        moves = {}
        for number in range(1, 7):
            moves[number] = (angle, speed, imax)
        return encode.move_all(moves)

    raise ValueError(f"unknown action: {action}")


class Handler(BaseHTTPRequestHandler):
    def reply(self, content_type, body):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        if self.path == "/":
            self.reply("text/html; charset=utf-8", PAGE.read_text(encoding="utf-8"))
        elif self.path == "/log":
            self.reply("text/plain; charset=utf-8", "\n".join(get_history()))
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/send":
            self.send_error(404)
            return
        length = int(self.headers["Content-Length"])
        try:
            form = json.loads(self.rfile.read(length))
            send(bus, build_message(form))
        except Exception as error:
            log(f"ERROR : {error!r}")
        self.reply("text/plain", "ok")

    def log_message(self, format, *args):
        pass  # keep the terminal for CAN frames only


def main():
    global bus
    bus = open_bus()
    threading.Thread(target=listen, args=(bus,), daemon=True).start()
    print(f"Open http://localhost:{PORT}")
    try:
        ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")


if __name__ == "__main__":
    main()