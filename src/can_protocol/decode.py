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
    name = find_name(receive_general_id, function)
    data = bytes(msg.data)

    if msg.is_extended_id or name == "unknown" or not 1 <= motor <= MOTOR_COUNT:
        return None

    result = {
        "type": name,
        "motor": motor,
    }

    if name == "ack":
        if len(data) == 2:
            result["function"] = find_name(general_id, data[0])
            result["status"] = find_name(ack_status, data[1])
        elif len(data) == 48:
            result["raw"] = data
        else:
            return None

    elif name == "driver_state":
        if len(data) != 1:
            return None
        ok = []
        faults = []
        for flag in driver_health_flags:
            print("data 0 : ",data[0])
            if data[0] & driver_health_flags[flag]:
                ok.append(flag)
            else:
                faults.append(flag)
        result["ok"] = ok
        result["faults"] = faults

    return result