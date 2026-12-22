import can
from can_protocol.protocol import id_individual
from can_protocol.protocol import id_broadcast
from can_protocol.protocol import playload_led
from can_protocol.protocol import payload_homing_mode
from can_protocol.protocol import payload_homing_dir
from can_protocol.protocol import format_playload_motor
from can_protocol.protocol import format_payload_homing
from can_protocol.protocol import MOTOR_COUNT
from can_protocol.protocol import MOVE_ALL_SIZE
from can_protocol.protocol import SLOT_SIZE
from can_protocol.protocol import playload_init
from can_protocol.protocol import playload_save_reload
from can_protocol.protocol import config_flags
from can_protocol.protocol import format_payload_config

def get_id(action, motor=None):
    if motor is None:
        return id_broadcast[action]
    return id_individual[motor][action]


def build(action, motor, data):
    msg =  can.Message(
        arbitration_id=get_id(action, motor),
        data=data,
        is_extended_id=False,
        is_fd=True,
        bitrate_switch=False,
    )
    print("MSG : ", msg)
    return msg


def stop(motor=None):
    return build("stop", motor, b"")

def desactivate(motor=None):
    return build("desactivate", motor, b"")

def init(init_option, motor=None):
    return build("init", motor, bytes([playload_init[init_option]]))

def config(motor, flags=(), ctrl=(), microsteps=16, ihold=0, irun=0, fullsteps=200, angle_min=0.0, angle_max=0.0, kp=0, ki=0, kd=0):
    data = format_payload_config(flags, ctrl, microsteps, ihold, irun, fullsteps, angle_min, angle_max, kp, ki, kd)
    return build("config", motor, data)

def save_reload(save_reload_option, motor=None):
    return build("save_reload", motor, bytes([playload_save_reload[save_reload_option]]))

def activate(motor=None):
    return build("activate", motor, b"")

def move(motor, angle, speed, imax):
    slot = format_playload_motor(angle, speed, imax)
    return build("movement", motor, slot + bytes(2))

# moves = {motor: (angle, speed, imax)}
def move_all(moves):
    payload = bytearray(MOVE_ALL_SIZE)
    for motor in moves:
        angle = moves[motor][0]
        speed = moves[motor][1]
        imax = moves[motor][2]
        offset = (motor - 1) * SLOT_SIZE
        payload[offset:offset + SLOT_SIZE] = format_playload_motor(angle, speed, imax)
    return build("movement", None, bytes(payload))


def homing(motor, mode, direction, speed):
    data = format_payload_homing(
        payload_homing_mode[mode],
        payload_homing_dir[direction],
        int(round(speed * 10)),
    )
    return build("homing", motor, data)

def led(color, motor=None):
    return build("led", motor, bytes([playload_led[color]]))
