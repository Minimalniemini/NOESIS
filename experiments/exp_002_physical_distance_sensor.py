import time
import board
import adafruit_vl53l1x


i2c = board.I2C()
sensor = adafruit_vl53l1x.VL53L1X(i2c)

sensor.start_ranging()

print("NOESIS - Distance sensor active")

try:
    while True:
        if sensor.data_ready:
            distance = sensor.distance
            sensor.clear_interrupt()

            print(f"Distance: {distance} cm")

        time.sleep(0.1)

except KeyboardInterrupt:
    print("Experiment stopped")

finally:
    sensor.stop_ranging()