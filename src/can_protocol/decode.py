from can_protocol.protocol import general_id
from can_protocol.protocol import receive_general_id
from can_protocol.protocol import ack_status
from can_protocol.protocol import driver_health_flags
from can_protocol.protocol import MOTOR_COUNT


def find_name(table, value):
    for name in table:
        if table[name] == value:
            return name
    return "unknown"


def decode(msg):
    function = msg.arbitration_id >> 4
    motor = msg.arbitration_id & 0xF
    data = bytes(msg.data)
    name = find_name(receive_general_id, function)
    if msg.is_extended_id or not 1 <= motor <= 6:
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