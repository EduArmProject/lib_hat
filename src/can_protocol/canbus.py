import can 
from can_protocol.encode import *
from can_protocol.decode import decode

CHANNEL = 'can0' #to do some test in local : "vcan0"
INTERFACE = 'socketcan'


class CanBus:
    def __init__(self, channel=CHANNEL, interface=INTERFACE):
        self.bus = can.Bus(interface=interface, channel=channel, fd=True)

    def send(self, msg):
        self.bus.send(msg)

    def receive(self, timeout=1.0):
        msg = self.bus.recv(timeout)
        if msg is None:
            return None
        return decode(msg)

    def close(self):
        self.bus.shutdown()

if __name__ == "__main__":

    led("blink")
    #bus = CanBus()
    """
    try:
        while True:
            frame = bus.receive()
            if frame is None:
                continue
            print(frame)
            
    except KeyboardInterrupt:
        pass
    finally:
        bus.close()
    """
    
