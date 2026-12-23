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
    if action == "init":
        return encode.init(form["init_option"], motor)
    if action == "save_reload":
        return encode.save_reload(form["save_option"], motor)
    if action == "homing":
        return encode.homing(motor, form["mode"], form["direction"],
                             float(form["homing_speed"]))
    if action == "movement":
        if motor is not None:
            return encode.move(motor, float(form["angle"]),
                               float(form["speed"]), int(form["imax"]))
        moves = {}
        for number, values in form["moves"].items():
            moves[int(number)] = (float(values[0]), float(values[1]), int(values[2]))
        if not moves:
            raise ValueError("coche au moins un moteur")
        return encode.move_all(moves)
    if action == "config":
        return encode.config(
            motor,
            flags=form["flags"],
            ctrl=form["ctrl"],
            microsteps=int(form["microsteps"]),
            ihold=int(form["ihold"]),
            irun=int(form["irun"]),
            fullsteps=int(form["fullsteps"]),
            angle_min=float(form["angle_min"]),
            angle_max=float(form["angle_max"]),
            kp=int(form["kp"]),
            ki=int(form["ki"]),
            kd=int(form["kd"]),
        )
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
            self.reply("application/json", json.dumps(get_history()))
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
            log("error", f"ERROR : {error!r}")
        self.reply("text/plain", "ok")

    def log_message(self, format, *args):
        pass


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