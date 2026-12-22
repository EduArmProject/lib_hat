"""
Check docs/CAN_FD.pdf to have more details
"""

import struct


# SEND MESSAGES

#-----------------------------------------------
# ID 
#-----------------------------------------------

general_id = {
    "stop"        : 0x00,
    "desactivate" : 0x01,
    "init"        : 0x20,
    "config"      : 0x21,
    "save_reload" : 0x22,
    "activate"    : 0x23,
    "movement"    : 0x40,
    "homing"      : 0x41,
    "led"         : 0x50,
}

# Building address 
#-----------------------------------------------

# build broadcast id by adding 0xF at the end of id_general
MOTOR_COUNT = 6

def build_id_broadcast(dic, broadcast=0xF):
    broadcast_id = {}
    for name, func in dic.items():
        broadcast_id[name] = (func << 4) | broadcast
    return broadcast_id


def build_id_individual(dic, motor_number):
    individual_id = {}
    for name, func in dic.items():
        individual_id[name] = (func << 4) | motor_number
    return individual_id


id_broadcast = build_id_broadcast(general_id)

# id_individual
id_individual = {}
for motor in range(1, MOTOR_COUNT + 1):
    id_individual[motor] = build_id_individual(general_id, motor)


#-----------------------------------------------
# PLAYLOAD 
#-----------------------------------------------

# Init

playload_init = {
    "re_init"        : 0x00,
    "clear_defaults" : 0x01,
    "get_info"       : 0x02,
    "reset"          : 0xFF
}

#-----------------------------------------------
# Config

config_flags = {
    "save_flash"    : 0x01,
    "read_request"  : 0x02,
    "reset_default" : 0x04,
}

config_ctrl = {
    "spreadcycle" : 0x01,
    "shaft_dir"   : 0x02,
    "stallguard"  : 0x04,
}

config_microsteps = {
    256 : 0,
    128 : 1,
    64  : 2,
    32  : 3,
    16  : 4,
    8   : 5,
    4   : 6,
    2   : 7,
    1   : 8,
}

CONFIG_STRUCT_FORMAT = "<BBHHH4xiiiii"  # 32 bytes

# Combine option names with OR: ["save_flash", "read_request"] -> 0x03
def combine_bits(names, table):
    value = 0
    for name in names:
        value = value | table[name]
    return value


def format_payload_config(flags, ctrl, microsteps, ihold, irun, fullsteps,
                          angle_min_deg, angle_max_deg, kp, ki, kd):
    flags_byte = combine_bits(flags, config_flags)
    ctrl_byte = combine_bits(ctrl, config_ctrl)
    ctrl_byte = ctrl_byte | (config_microsteps[microsteps] << 4)

    return struct.pack(
        CONFIG_STRUCT_FORMAT,
        flags_byte,
        ctrl_byte,
        ihold,
        irun,
        fullsteps,
        int(round(angle_min_deg * 1000)),
        int(round(angle_max_deg * 1000)),
        kp,
        ki,
        kd,
    )

#-----------------------------------------------
# Save reload

playload_save_reload = {
    "CMD_SAVE_ALL"     : 0x01,
    "CMD_REBOOT_MCU"   : 0x02,
    "CMD_LOAD_DEFAULT" : 0x04
}

#-----------------------------------------------
# Movement

MOTOR_COUNT = 6
SLOT_SIZE = 10
MOVE_SIZE = 12
MOVE_ALL_SIZE = 64

# angle int32 (mdeg) + speed uint32 (mdeg/s) + imax uint16 (mA)
def format_playload_motor(angle_deg, speed_dps, imax_ma):
    angle_mdeg = int(round(angle_deg * 1000))
    speed_mdps = int(round(speed_dps * 1000))
    return struct.pack("<iIH", angle_mdeg, speed_mdps, int(imax_ma))

#-----------------------------------------------
# Homming

payload_homing_mode = {
    "current_zero": 0x00,
    "stallguard"  : 0x01,
    "index"       : 0x02,
}

payload_homing_dir = {
    "positive": 0x01,
    "negative": 0xFF,
}

def format_payload_homing(mode, direction, speed_dsps):
    return struct.pack("<BBH", mode & 0xFF, direction & 0xFF, int(speed_dsps) & 0xFFFF)

#-----------------------------------------------
# Led

playload_led = {
    "green" : 0x00,
    "blue"  : 0x01,
    "off"   : 0x02,
    "blink" : 0xFF,
}

# RECEIVE MESSAGE

#-----------------------------------------------
# ID 
#-----------------------------------------------

receive_general_id = {
    "alert"        : 0x02,
    "ack"          : 0x03,
    "driver_state" : 0x04,
    "heartbeat"    : 0x7F,
}


#-----------------------------------------------
# PLAYLOAD 
#-----------------------------------------------

ack_status = {
    "ok": 0x00,
    "invalid_param": 0x01,
    "error": 0x02,
}

driver_health_flags = {
    "fdcan_tcan": 0x01,  
    "uart_tmc": 0x02,    
    "dip": 0x04,         
    "encoder": 0x08,     
}