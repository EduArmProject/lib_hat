import struct

from can_protocol import protocol as p
from can_protocol.decode import find_name


def bit_names(table, value):
    return [name for name in table if value & table[name]]


def describe_command(msg):
    function = msg.arbitration_id >> 4
    address = msg.arbitration_id & 0xF
    name = find_name(p.general_id, function)
    target = "broadcast" if address == 0xF else f"moteur {address}"
    data = bytes(msg.data)
    lines = [f"{name} -> {target}"]

    if name == "led" and len(data) == 1:
        lines.append(f"couleur={find_name(p.playload_led, data[0])}")

    elif name == "init" and len(data) == 1:
        lines.append(f"option={find_name(p.playload_init, data[0])}")

    elif name == "save_reload" and len(data) == 1:
        lines.append(f"option={find_name(p.playload_save_reload, data[0])}")

    elif name == "homing" and len(data) == 4:
        mode, direction, speed = struct.unpack("<BBH", data)
        lines.append(f"mode={find_name(p.payload_homing_mode, mode)}, "
                     f"sens={find_name(p.payload_homing_dir, direction)}, "
                     f"vitesse={speed / 10} °/s")

    elif name == "movement" and len(data) in (12, 64):
        count = 1 if len(data) == 12 else 6
        for i in range(count):
            slot = data[i * 10:i * 10 + 10]
            if slot == bytes(10):
                continue
            angle, speed, imax = struct.unpack("<iIH", slot)
            number = address if count == 1 else i + 1
            lines.append(f"M{number}: angle={angle / 1000}°, "
                         f"vitesse={speed / 1000} °/s, imax={imax} mA")

    elif name == "config" and len(data) == 32:
        v = struct.unpack("<BBHHH4xiiiii", data)
        microsteps = find_name(p.config_microsteps, v[1] >> 4)
        lines.append(f"flags={bit_names(p.config_flags, v[0])}")
        lines.append(f"ctrl={bit_names(p.config_ctrl, v[1])}, micro-pas={microsteps}")
        lines.append(f"ihold={v[2]}, irun={v[3]}, fullsteps={v[4]}")
        lines.append(f"angle_min={v[5] / 1000}°, angle_max={v[6] / 1000}°")
        lines.append(f"kp={v[7]}, ki={v[8]}, kd={v[9]}")

    return lines


def format_tx(msg):
    data = bytes(msg.data)
    header = f"TX -> ID 0x{msg.arbitration_id:03X} | DLC {len(data)} | {data.hex(' ')}"
    return header + "".join(f"\n      {line}" for line in describe_command(msg))


def format_rx(frame):
    header = f"RX <- ID 0x{frame['id']:03X} | DLC {frame['dlc']} | {frame['raw']}"
    hidden = ("id", "dlc", "raw")
    details = ", ".join(f"{k}={v}" for k, v in frame.items() if k not in hidden)
    return f"{header}\n      {details}"