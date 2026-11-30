# Component 1: LCD screen
# Wiring: GND -> GND, VCC -> VBUS, SDA -> GP0, SCL -> GP1
from machine import I2C, Pin
from lcd_i2c import LCDClass
import time

i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=100000)

# Should print [39] (0x27). If it prints [63], use addr=0x3F below.
print("I2C devices found:", i2c.scan())

lcd = LCDClass(i2c, addr=0x27)
lcd.show("Hello, Philly!", "LCD test")
time.sleep(2)

count = 0
while True:
    lcd.show("LCD is working", f"Count: {count}")
    count += 1
    time.sleep(1)
