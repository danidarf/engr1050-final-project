# Layer Up: a weather station that tells you what to wear

ENGR 1050 final project, Fall 2026. A Raspberry Pi Pico W shows live Philadelphia weather on a 16x2 LCD and uses a small neural network to recommend no jacket, a light jacket, or a heavy jacket.

**Website:** https://danidarf.github.io/engr1050-final-project/

## Files

```
index.html, components.html, demo.html   the project website
style.css                                site styling
media/                                   photos, videos, plots
code/colab/jacket_model.ipynb            trains the jacket model, exports jacket_model.py
code/pico/01_lcd_test.py                 component tests
code/pico/02_buttons_leds_buzzer.py
code/pico/03_wifi_weather_test.py
code/pico/04_model_test.py
code/pico/main.py                        the full station
code/pico/lcd_i2c.py                     LCD driver
code/pico/jacket_model.py                trained weights (made by the notebook)
code/pico/secrets_example.py             copy to secrets.py with your WiFi
```

## Run it

1. Flash the Pico W MicroPython firmware.
2. Wire it up (see the components page).
3. In Thonny, save `main.py`, `lcd_i2c.py`, `jacket_model.py`, and `secrets.py` to the Pico.
4. Power it up.

Weather data: [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). Site built from the [ENGR 1050 project template](https://github.com/natrask/engr1050-project-template).
