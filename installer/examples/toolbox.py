# Calls the Macintosh Toolbox with ctypes.
import ctypes

mac = ctypes.ToolboxDLL("InterfaceLib")


def gestalt(selector):
    value = ctypes.c_long()
    if mac.Gestalt(int.from_bytes(selector), ctypes.byref(value)):
        return None
    return value.value


system = gestalt(b"sysv")
print(f"Mac OS {system >> 8:x}.{system >> 4 & 15}.{system & 15}")
print(f"{gestalt(b'ram ') / 1048576:.0f} MB of memory")
print(f"On for {mac.TickCount() / 60.15 / 60:.1f} minutes")
mac.SysBeep(1)
