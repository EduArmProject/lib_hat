import sys
import threading
import time
from collections import deque

import can

from can_protocol import encode
from can_protocol.canbus import CanBus
from show import format_rx, format_tx

COLORS = {
    "tx": "\033[96m",
    "rx": "\033[92m",
    "error": "\033[91m",
}
RESET = "\033[0m"

history = deque(maxlen=50)
lock = threading.Lock()


def log(kind, text):
    print(f"{COLORS[kind]}{text}{RESET}", flush=True)
    with lock:
        history.append({"kind": kind, "text": text})


def get_history():
    with lock:
        return list(history)


def open_bus():
    if "--vcan" in sys.argv:
        return CanBus(channel="vcan0")
    return CanBus()


def send(bus, msg):
    try:
        bus.send(msg)
    except can.CanError as error:
        log("error", f"TX ERROR : {error}")
        return
    log("tx", format_tx(msg))


def listen(bus):
    while True:
        try:
            frame = bus.receive()
        except can.CanError as error:
            log("error", f"RX ERROR : {error}")
            time.sleep(1)
            continue
        if frame is not None:
            log("rx", format_rx(frame))


def main():
    bus = open_bus()
    try:
        send(bus, encode.led("blink"))
        print("Listening... Ctrl+C to quit")
        listen(bus)
    except KeyboardInterrupt:
        pass
    finally:
        bus.close()


if __name__ == "__main__":
    main()