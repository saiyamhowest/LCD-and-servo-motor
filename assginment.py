import smbus
import time
from RPi import GPIO

# LCD SETUP 
I2C_ADDR = 0x27
LCD_WIDTH = 16
LCD_CHR = 1
LCD_CMD = 0
LCD_LINE_1 = 0x80
LCD_LINE_2 = 0x80 | 0x40
LCD_BACKLIGHT = 0x08
ENABLE = 0x04
E_PULSE = 0.0002
E_DELAY = 0.0002

i2c = smbus.SMBus(1)

def set_data_bits(byte, mode):  # mode instruction or data
    MSNibble = byte & 0xF0
    LSNibble = (byte & 0x0F) << 4
    send_byte_with_e_toggle(MSNibble | LCD_BACKLIGHT | mode)
    send_byte_with_e_toggle(LSNibble | LCD_BACKLIGHT | mode)


def send_byte_with_e_toggle(data):
    # Toggle enable
    time.sleep(E_DELAY)
    i2c.write_byte(I2C_ADDR, data | ENABLE)
    time.sleep(E_PULSE)
    i2c.write_byte(I2C_ADDR, data & (~ENABLE & 0xFF))
    time.sleep(E_DELAY)


def send_instruction(byte):
    set_data_bits(byte, LCD_CMD)


def send_character(byte):
    set_data_bits(byte, LCD_CHR)


def send_string(text):
    for char in text:
        send_character(ord(char))
        

def LCD_init():
    time.sleep(0.05)
    send_byte_with_e_toggle(0x30)
    send_byte_with_e_toggle(0x30)
    send_byte_with_e_toggle(0x20)

    send_instruction(0x2f)
    send_instruction(0x0C)
    send_instruction(0x0E)
    send_instruction(0x01)
    time.sleep(E_DELAY)

GPIO
GPIO.setmode(GPIO.BCM)

SERVO_PIN = 18
BUTTON_PIN = 17

GPIO.setup(SERVO_PIN, GPIO.OUT)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

#  SERVO 
def angle_to_DC(angle):
    return (angle / 18) + 2.5

servoPWM = GPIO.PWM(SERVO_PIN, 50)
servoPWM.start(angle_to_DC(0))

# ADC (A2 CHANNEL)
ADC_ADDR = 0x48

def read_analog():
    try:
        i2c.write_byte(ADC_ADDR, 0x94)
        i2c.read_byte(ADC_ADDR)   # IMPORTANT
        value = i2c.read_byte(ADC_ADDR)
        return value
    except:
        return 0


LCD_init()
system_on = True


try:
    while True:

        # Toggle ON/OFF
        if GPIO.input(BUTTON_PIN) == GPIO.LOW:
            system_on = not system_on
            time.sleep(0.3)

        if system_on:
            analog_val = read_analog()

            # Map to servo angle
            angle = int((analog_val / 255) * 180)

            servoPWM.ChangeDutyCycle(angle_to_DC(angle))

            send_instruction(LCD_LINE_1)
            send_string(f"Analog:{analog_val}".ljust(16))

            send_instruction(LCD_LINE_2)
            send_string(f"Angle:{angle}".ljust(16))

        else:
            servoPWM.ChangeDutyCycle(0)

            send_instruction(LCD_LINE_1)
            send_string("System OFF")

            send_instruction(LCD_LINE_2)
            send_string("")

        time.sleep(0.2)

except KeyboardInterrupt:
    pass

finally:
    servoPWM.stop()
    GPIO.cleanup()