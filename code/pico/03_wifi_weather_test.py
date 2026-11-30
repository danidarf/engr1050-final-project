# Component 3: WiFi + live weather from Open-Meteo (free, no API key)
import network
import time
import requests
from secrets import WIFI_SSID, WIFI_PASSWORD

URL = ("https://api.open-meteo.com/v1/forecast?latitude=39.9522&longitude=-75.1932"
       "&current=temperature_2m,apparent_temperature,relative_humidity_2m,"
       "wind_speed_10m,cloud_cover,weather_code"
       "&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FNew_York")

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(WIFI_SSID, WIFI_PASSWORD)

print("Connecting to WiFi...")
for i in range(30):
    if wlan.isconnected():
        break
    time.sleep(0.5)
print("Connected:", wlan.isconnected(), wlan.ifconfig()[0])

r = requests.get(URL)
data = r.json()
r.close()

now = data["current"]
print("Time:      ", now["time"])
print("Temp (F):  ", now["temperature_2m"])
print("Feels (F): ", now["apparent_temperature"])
print("Humidity %:", now["relative_humidity_2m"])
print("Wind (mph):", now["wind_speed_10m"])
print("Clouds %:  ", now["cloud_cover"])
print("Code:      ", now["weather_code"])
