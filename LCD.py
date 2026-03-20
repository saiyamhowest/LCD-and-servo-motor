import smbus
import time


I2C_ADDR = 0x27
LCD_WIDTH = 16
LCD_CHR = 1
LCD_CMD = 0
LCD_LINE_1 = 0x80
LCD_LINE_2 = 0x80 | 0x40
LCD_BACKLIGHT = 0x08
LCD_RW = 0x00
ENABLE = 0x04
INVERSE_ENABLE = 0b11111011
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

    
    send_instruction(0x2f)  # Function set 4 bit
    send_instruction(0x0C)  # display on
    send_instruction(0x0E)  # entry mode
    send_instruction(0x01)  # clear display

    time.sleep(E_DELAY)


# --- MAIN PROGRAM ---

LCD_init()

time.sleep(5)

send_instruction(LCD_LINE_1)
send_string("Meow")

send_instruction(LCD_LINE_2)
send_string("Ghop ghop ghop")