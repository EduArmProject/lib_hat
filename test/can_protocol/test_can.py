import sys
import threading
import time
from collections import deque

import can

from can_protocol import encode
from can_protocol.canbus import CanBus

# Last frames, shown by the web page
history = deque(maxlen=50)
lock = threading.Lock()


def log(text):
    print(text, flush=True)
    with lock:
        history.append(text)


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
        log(f"TX ERROR : {error}")
        return
    log(f"MSG : {msg}")


def listen(bus):
    while True:
        try:
            frame = bus.receive()
        except can.CanError as error:
            log(f"RX ERROR : {error}")
            time.sleep(1)
            continue
        if frame is not None:
            log(f"RX  : {frame}")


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