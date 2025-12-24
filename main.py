import serial
import pyvjoy
import threading
import time

throttle = serial.Serial('COM7', 115200, timeout=1)
vj = pyvjoy.VJoyDevice(1)

latest_levers = [0] * 3
lock = threading.Lock()

currentFlaps = 0

def map_angle_to_axis(angle, min, max, deadzoneLow, deadzoneHigh, deadzoneCenter, secondHalf, invert):
    angle *= (32768 / 1024)

    angle = (angle * (32768 / (max - min))) - (min * (32768 / (max - min)))

    if (secondHalf == True):
        angle = ((0.5 * angle) + 16384)

        if (angle < 16384):
            angle = 16384

        if angle < (deadzoneLow + 16384):
            angle = 16384
    else:
        if angle < deadzoneLow:
            angle = 0
    
    if angle > (32768 - deadzoneHigh):
        angle = 32768

    if (16384 - deadzoneCenter) < angle < (16384 + deadzoneCenter):
        angle = 16384
    
    if (invert == True):
        angle = 32767 + (angle * -1)

        if (secondHalf == True):
            angle = angle + 16384

    return int(angle)

def read_levers():
    global latest_levers
    while True:
        inputs = throttle.readline().decode(errors='ignore').strip()
        values = inputs.split(",")
        if len(values) == 3:
            with lock:
                latest_levers = list(map(int, values))

threading.Thread(target=read_levers, daemon=True).start()

while True:
    with lock:
        levers = latest_levers.copy()

        leftEngine = map_angle_to_axis(levers[0], 22700, 28700, 400, 800, 0, True, True)
        rightEngine = map_angle_to_axis(levers[1], 10200, 17400, 500, 400, 0, True, False)
        flaps = map_angle_to_axis(levers[2], 9700, 17700, 300, 300, 0, False, True)

        vj.set_axis(pyvjoy.HID_USAGE_X, leftEngine)
        vj.set_axis(pyvjoy.HID_USAGE_Y, rightEngine)
        vj.set_axis(pyvjoy.HID_USAGE_Z, flaps)

    time.sleep(0.008)  # Run at ~125 Hz