import board
import adafruit_dht
from gpiozero import LED
from RPLCD.i2c import CharLCD
import time
import requests

TOKEN = "8607858294:AAGxpAxVN9M-dV1FuT1QvFPxbsX4ZMft1b0"
CHAT_ID = "8678023087"

def send_telegram(msg):
    try:
        url = "https://api.telegram.org/bot" + TOKEN + "/sendMessage"
        data = {"chat_id": CHAT_ID, "text": msg}
        requests.post(url, data=data, timeout=5)
    except:
        print("Telegram send error")

print("System starting...")
time.sleep(10)

dht_device = adafruit_dht.DHT11(board.D4)

red = LED(17)
yellow = LED(27)
green = LED(22)

lcd = CharLCD('PCF8574', 0x27)

# startup LED test
for led in [red, yellow, green]:
    led.on()
    time.sleep(0.5)
    led.off()

last_status = None

while True:

    try:
        lcd.clear()

        temp = dht_device.temperature

        lcd.write_string("Temp: " + str(temp) + "C")

        red.off()
        yellow.off()
        green.off()

        if temp < 25:
            status = "COOL"
            green.on()

        elif 25 <= temp < 37:
            status = "NORMAL"
            yellow.on()

        else:
            status = "HOT"
            red.on()

        lcd.cursor_pos = (1,0)
        lcd.write_string("Status: " + status)

        if status != last_status:

            if status == "HOT":
                send_telegram("ALERT HOT Temperature: " + str(temp) + "C")

            elif status == "COOL":
                send_telegram("ALERT COLD Temperature: " + str(temp) + "C")

        last_status = status

    except RuntimeError:
        time.sleep(2)
        continue

    except Exception as e:
        print(e)
        time.sleep(2)

    time.sleep(2)