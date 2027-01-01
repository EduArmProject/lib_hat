import can
from can_protocol.protocol import general_id
from can_protocol.protocol import id_individual
from can_protocol.protocol import id_broadcast
from can_protocol.protocol import playload_led
from can_protocol.protocol import playload_init
from can_protocol.protocol import playload_save_reload
from can_protocol.protocol import payload_homing_mode
from can_protocol.protocol import payload_homing_dir
from can_protocol.protocol import format_playload_motor
from can_protocol.protocol import format_payload_homing
from can_protocol.protocol import format_payload_config
from can_protocol.protocol import receive_general_id
from can_protocol.protocol import ack_status
from can_protocol.protocol import driver_health_flags
from can_protocol.protocol import MOTOR_COUNT
from can_protocol.protocol import MOVE_ALL_SIZE
from can_protocol.protocol import SLOT_SIZE

CHANNEL = "can0"  # local tests: "vcan0"
INTERFACE = "socketcan"

#-----------------------------------------------
# search function
#-----------------------------------------------

def get_id(action, motor=None):
    if motor is None:
        return id_broadcast[action]
    return id_individual[motor][action]

def find_name(table, value):
    for name in table:
        if table[name] == value:
            return name
    return "unknown"


class CanBus:
    def __init__(self, channel=CHANNEL, interface=INTERFACE):
        self.bus = can.Bus(
            interface=interface, 
            channel=channel, 
            fd=True
        )

    #-----------------------------------------------
    # Generic functions
    #-----------------------------------------------

    def build(self, action, motor, data):
        return can.Message(
            arbitration_id=get_id(action, motor),
            data=data,
            is_extended_id=False,
            is_fd=True,
            bitrate_switch=True,
            is_rx=False,
        )

    def send(self, msg):
        self.bus.send(msg)

    def send_frame(self, action, motor, data):
        msg = self.build(action, motor, data)
        self.send(msg)
        print("TX : ", msg, flush=True)
        return msg

    def receive(self, timeout=1.0):
        msg = self.bus.recv(timeout)
        if msg is None:
            return None
        print("RX : ", msg, flush=True)
        return self.decode(msg)

    def close(self):
        self.bus.shutdown()

    #-----------------------------------------------
    # TX functions
    #-----------------------------------------------

    def stop(self, motor=None):
        return self.send_frame("stop", motor, b"")

    def desactivate(self, motor=None):
        return self.send_frame("desactivate", motor, b"")

    def activate(self, motor=None):
        return self.send_frame("activate", motor, b"")

    def init(self, init_option, motor=None):
        data = bytes([playload_init[init_option]])
        return self.send_frame("init", motor, data)

    def save_reload(self, save_reload_option, motor=None):
        data = bytes([playload_save_reload[save_reload_option]])
        return self.send_frame("save_reload", motor, data)

    def config(self, flags=(), ctrl=(), microsteps=16, ihold=0, irun=0,
               fullsteps=200, angle_min=0.0, angle_max=0.0, kp=0, ki=0, kd=0, motor=None):
        data = format_payload_config(flags, ctrl, microsteps, ihold, irun,
                                     fullsteps, angle_min, angle_max, kp, ki, kd)
        return self.send_frame("config", motor, data)

    def homing(self, mode, direction, speed, motor=None):
        data = format_payload_homing(
            payload_homing_mode[mode],
            payload_homing_dir[direction],
            int(round(speed * 10)),
        )
        return self.send_frame("homing", motor, data)

    def led(self, color, motor=None):
        data = bytes([playload_led[color]])
        return self.send_frame("led", motor, data)

    # One motor; if motor = None --> boradcast
    def move_one_motor(self, angle, speed, imax, motor=None):
        slot = format_playload_motor(angle, speed, imax)
        return self.send_frame("movement", motor, slot + bytes(2))

    # Broadcast, different values; moves: {motor: (angle, speed, imax)}
    def move_all_motors(self, moves):
        payload = bytearray(MOVE_ALL_SIZE)
        for motor in moves:
            if not 1 <= motor <= MOTOR_COUNT:
                raise ValueError(f"invalid motor: {motor}")
            angle = moves[motor][0]
            speed = moves[motor][1]
            imax = moves[motor][2]
            offset = (motor - 1) * SLOT_SIZE
            payload[offset:offset + SLOT_SIZE] = format_playload_motor(angle, speed, imax)
        return self.send_frame("movement", None, bytes(payload))

    #-----------------------------------------------
    # RX functions
    #-----------------------------------------------

    def decode(self, msg):
        function = msg.arbitration_id >> 4
        motor = msg.arbitration_id & 0xF
        data = bytes(msg.data)
        name = find_name(receive_general_id, function)
        if msg.is_extended_id or not 1 <= motor <= MOTOR_COUNT:
            name = "unknown"

        result = {
            "type": name,
            "motor": motor,
            "id": msg.arbitration_id,
            "dlc": len(data),
            "raw": data.hex(" "),
        }

        if name == "ack" and len(data) == 2:
            result["function"] = find_name(general_id, data[0])
            result["status"] = find_name(ack_status, data[1])

        if name == "driver_state" and len(data) == 1:
            result["ok"] = []
            result["faults"] = []
            for flag in driver_health_flags:
                if data[0] & driver_health_flags[flag]:
                    result["ok"].append(flag)
                else:
                    result["faults"].append(flag)

        return result


if __name__ == "__main__":

    #led("blink")
    bus = CanBus()
    bus.led("green")
    bus.move_one_motor(100, 100, 100, 2)
    bus.close()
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
    
