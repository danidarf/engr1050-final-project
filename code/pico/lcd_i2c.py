# Driver for a 16x2 LCD with an I2C backpack (SunFounder LCD1602)
import time


class LCDClass:
    def __init__(self, i2c, addr=0x27):
        self.i2c = i2c
        self.addr = addr
        self.backlight = 0x08
        time.sleep_ms(50)

        # Startup sequence that puts the LCD in 4-bit mode
        for i in range(3):
            self.write4(0x30)
            time.sleep_ms(5)
        self.write4(0x20)
        self.command(0x28)
        self.command(0x0C)
        self.command(0x06)
        self.clear()

    def write4(self, byte):
        # Send 4 bits, then pulse the enable pin so the LCD reads them
        self.i2c.writeto(self.addr, bytes([byte | self.backlight]))
        self.i2c.writeto(self.addr, bytes([byte | 0x04 | self.backlight]))
        self.i2c.writeto(self.addr, bytes([byte | self.backlight]))
        time.sleep_us(50)

    def send(self, value, mode):
        self.write4((value & 0xF0) | mode)
        self.write4(((value << 4) & 0xF0) | mode)

    def command(self, cmd):
        self.send(cmd, 0)
        time.sleep_ms(2)

    def clear(self):
        self.command(0x01)

    def write(self, text, row):
        self.command(0x80 + 0x40 * row)
        text = text[:16]
        text = text + " " * (16 - len(text))
        for ch in text:
            self.send(ord(ch), 1)

    def show(self, line1, line2=""):
        self.write(line1, 0)
        self.write(line2, 1)
