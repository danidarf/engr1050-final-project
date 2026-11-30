# Weather station + jacket recommender (runs on the Pico W at power-up)
# Needs on the Pico: main.py, lcd_i2c.py, jacket_model.py, secrets.py
from machine import Pin, I2C
import network
import requests
import math
import time
from lcd_i2c import LCDClass
from secrets import WIFI_SSID, WIFI_PASSWORD
import jacket_model

URL = ("https://api.open-meteo.com/v1/forecast?latitude=39.9522&longitude=-75.1932"
       "&current=temperature_2m,apparent_temperature,relative_humidity_2m,"
       "wind_speed_10m,cloud_cover,weather_code"
       "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
       "&temperature_unit=fahrenheit&wind_speed_unit=mph"
       "&timezone=America%2FNew_York&forecast_days=1")

CONDITIONS = {0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast",
              45: "Fog", 48: "Fog", 51: "Drizzle", 53: "Drizzle", 55: "Drizzle",
              61: "Light rain", 63: "Rain", 65: "Heavy rain", 71: "Light snow",
              73: "Snow", 75: "Heavy snow", 80: "Showers", 81: "Showers",
              82: "Heavy showers", 95: "Thunderstorm"}

REFRESH_SECONDS = 600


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


class JacketModelClass:
    # Same network as the notebook, written without torch so it runs on the Pico
    def __init__(self, W1, b1, W2, b2):
        self.W1 = W1
        self.b1 = b1
        self.W2 = W2
        self.b2 = b2

    def forward(self, x):
        h1 = []
        for i in range(len(self.W1)):
            z = self.b1[i]
            for j in range(len(x)):
                z += self.W1[i][j] * x[j]
            h1.append(math.tanh(z))
        y = self.b2[0]
        for i in range(len(h1)):
            y += self.W2[0][i] * h1[i]
        return 1 / (1 + math.exp(-y))


def normalize(weather):
    x = [weather["temp"], weather["humidity"], weather["wind"], weather["clouds"]]
    return [(x[i] - jacket_model.MEAN[i]) / jacket_model.STD[i] for i in range(4)]


def recommend(weather):
    x = normalize(weather)
    p_any = anyJacketModel.forward(x)
    p_heavy = heavyJacketModel.forward(x)
    if p_heavy > 0.5:
        choice = 2
    elif p_any > 0.5:
        choice = 1
    else:
        choice = 0
    return choice, p_any, p_heavy


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)
    for i in range(30):
        if wlan.isconnected():
            return True
        time.sleep(0.5)
    return False


def get_weather():
    r = requests.get(URL)
    data = r.json()
    r.close()
    now = data["current"]
    today = data["daily"]
    return {
        "time": now["time"][11:16],
        "temp": now["temperature_2m"],
        "feels": now["apparent_temperature"],
        "humidity": now["relative_humidity_2m"],
        "wind": now["wind_speed_10m"],
        "clouds": now["cloud_cover"],
        "condition": CONDITIONS.get(now["weather_code"], f"Code {now['weather_code']}"),
        "high": today["temperature_2m_max"][0],
        "low": today["temperature_2m_min"][0],
        "rain": today["precipitation_probability_max"][0],
    }


def screen_text(screen, w, choice, p_any, p_heavy):
    if screen == 0:
        return f"Philly    {w['time']}", f"{round(w['temp'])}F feels {round(w['feels'])}F"
    if screen == 1:
        return f"Jacket: {JACKETS[choice]}", f"any {round(100*p_any)}% hvy {round(100*p_heavy)}%"
    if screen == 2:
        return f"Hi {round(w['high'])}F  Lo {round(w['low'])}F", f"Rain chance {w['rain']}%"
    return w["condition"], f"{round(w['wind'])}mph wind {w['humidity']}%RH"


print("Program is running")

JACKETS = ["NONE", "LIGHT", "HEAVY"]

lcd = LCDClass(I2C(0, sda=Pin(0), scl=Pin(1), freq=100000), addr=0x27)
nextButton = ButtonClass(pin_number=2)
refreshButton = ButtonClass(pin_number=3)
jacketLEDs = [LEDClass(16), LEDClass(17), LEDClass(18)]
statusLED = LEDClass(19)
buzzer = BuzzerClass(15)

anyJacketModel = JacketModelClass(*jacket_model.ANY_JACKET)
heavyJacketModel = JacketModelClass(*jacket_model.HEAVY_JACKET)

lcd.show("Weather station", "Connecting...")
statusLED.toggle()
if not connect_wifi():
    lcd.show("WiFi failed", "Check secrets.py")
    raise SystemExit
statusLED.toggle()

screen = 0
last_choice = -1
last_update = -REFRESH_SECONDS
weather = None

while True:
    if refreshButton.catchPress():
        last_update = -REFRESH_SECONDS
    if nextButton.catchPress():
        screen = (screen + 1) % 4

    if time.time() - last_update >= REFRESH_SECONDS:
        statusLED.toggle()
        try:
            weather = get_weather()
            choice, p_any, p_heavy = recommend(weather)
            print(f"{weather['time']} temp: {weather['temp']}, feels: {weather['feels']}, jacket: {JACKETS[choice]}, P(any): {p_any:.2f}, P(heavy): {p_heavy:.2f}")
        except Exception as e:
            print("Fetch failed:", e)
        statusLED.toggle()
        last_update = time.time()

        if weather is not None and choice != last_choice:
            for i in range(3):
                if (i == choice) != jacketLEDs[i].state:
                    jacketLEDs[i].toggle()
            buzzer.beep(choice + 1)
            last_choice = choice

    if weather is not None:
        line1, line2 = screen_text(screen, weather, choice, p_any, p_heavy)
        lcd.show(line1, line2)
    time.sleep(0.1)
