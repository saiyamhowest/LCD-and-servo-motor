from RPi import GPIO
import time 

GPIO.setmode(GPIO.BCM)
ledPin =17
GPIO.setup(ledPin, GPIO.OUT)

def send_byte(data):
    for i in range(8):
        bit_result = data & (1<<i)
        if bit_result > 0:
            bit_result = 1 
        GPIO.output(ledPin, bit_result)
        time.sleep(0.2)
    

def send_string(text):
    for char in text:
        ascii_val = ord(char)
        print(ascii_val)
        send_byte(ascii_val)
    GPIO.output(ledPin, 0) #make sure led turn off 

send_string("Hello saiyam")        


GPIO.cleanup()