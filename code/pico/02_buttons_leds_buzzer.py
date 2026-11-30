# Component 2: kit buttons, LEDs and buzzer
# Jumpers: K1 -> GP2, K2 -> GP3, LED1-LED4 -> GP16-GP19, BEEP -> GP15
from machine import Pin
import time


class ButtonClass:
    def __init__(self, pin_number):
        self.button = Pin(pin_number, Pin.IN, Pin.PULL_DOWN)
        self.oldbuttonstate = self.button.value()

    def catchPress(self):
        newbuttonstate = self.button.value()
        if self.oldbuttonstate == 0 and newbuttonstate == 1:
            self.oldbuttonstate = newbuttonstate
            return True
        self.oldbuttonstate = newbuttonstate
        time.sleep(0.01)
        return False


class LEDClass:
    def __init__(self, pin_number, initial_state=False):
        self.led = Pin(pin_number, Pin.OUT)
        self.state = initial_state
        if self.state:
            self.led.on()
        else:
            self.led.off()

    def toggle(self):
        if self.state:
            self.led.off()
            self.state = False
        else:
            self.led.on()
            self.state = True


class BuzzerClass:
    def __init__(self, pin_number):
        self.buzzer = Pin(pin_number, Pin.OUT)
        self.buzzer.off()

    def beep(self, times=1):
        for i in range(times):
            self.buzzer.on()
            time.sleep(0.08)
            self.buzzer.off()
            time.sleep(0.08)


print("Program is running")

nextButton = ButtonClass(pin_number=2)
refreshButton = ButtonClass(pin_number=3)
leds = [LEDClass(16), LEDClass(17), LEDClass(18), LEDClass(19)]
buzzer = BuzzerClass(15)

# K1 moves the lit LED along; K2 beeps
current = 0
leds[current].toggle()

while True:
    if nextButton.catchPress():
        leds[current].toggle()
        current = (current + 1) % 4
        leds[current].toggle()
        print(f"LED{current + 1} on")

    if refreshButton.catchPress():
        print("Beep!")
        buzzer.beep(2)
