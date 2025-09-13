# -*- coding: utf-8 -*-
import smbus2 as smbus   # use smbus2 for better compatibility
import math
import time

# MPU6050 Registers
MPU6050_ADDR = 0x68
PWR_MGMT_1   = 0x6B
ACCEL_XOUT_H = 0x3B

# Setup I2C
bus = smbus.SMBus(1)

# Wake up MPU6050 (it starts in sleep mode)
bus.write_byte_data(MPU6050_ADDR, PWR_MGMT_1, 0)

def read_raw_data(addr):
    """Read raw 16-bit value from MPU6050 register"""
    high = bus.read_byte_data(MPU6050_ADDR, addr)
    low = bus.read_byte_data(MPU6050_ADDR, addr+1)
    value = ((high << 8) | low)
    if value > 32767:
        value -= 65536
    return value

def get_fall_status():
    """Take one sensor reading and return status as dict"""
    try:
        ACCEL_SCALE = 16384.0  # LSB/g at +/-2g

        # Read accelerometer values
        acc_x = read_raw_data(ACCEL_XOUT_H) / ACCEL_SCALE
        acc_y = read_raw_data(ACCEL_XOUT_H+2) / ACCEL_SCALE
        acc_z = read_raw_data(ACCEL_XOUT_H+4) / ACCEL_SCALE

        # Total acceleration magnitude
        acc_total = math.sqrt(acc_x**2 + acc_y**2 + acc_z**2)

        fall_detected = acc_total > 2   # threshold

        return {
            "fall_detected": fall_detected,
            "acc_total_g": round(acc_total, 2),
            "ax": round(acc_x, 2),
            "ay": round(acc_y, 2),
            "az": round(acc_z, 2)
        }

    except Exception as e:
        return {"error": str(e)}

# For standalone testing
if __name__ == "__main__":
    print("Testing one fall detection reading...")
    print(get_fall_status())
