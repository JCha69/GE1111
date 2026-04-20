from machine import Pin, I2C, PWM
import utime
import random

# LCD class
class I2cLcd:
    LCD_CLR = 0x01
    LCD_HOME = 0x02
    LCD_ENTRY_MODE = 0x04
    LCD_DISPLAY_CTRL = 0x08
    LCD_SHIFT = 0x10
    LCD_FUNCTION = 0x20
    LCD_SET_CGRAM = 0x40
    LCD_SET_DDRAM = 0x80

    ENTRY_LEFT = 0x02
    ENTRY_SHIFT_DECREMENT = 0x00

    DISPLAY_ON = 0x04
    CURSOR_OFF = 0x00
    BLINK_OFF = 0x00

    FUNCTION_2LINES = 0x08
    FUNCTION_4BIT = 0x00
    FUNCTION_5X8DOTS = 0x00

    BACKLIGHT = 0x08
    ENABLE = 0x04
    READ_WRITE = 0x02
    REGISTER_SELECT = 0x01

    # set up LCD screen
    def __init__(self, i2c, addr, num_lines=2, num_columns=16):
        self.i2c = i2c
        self.addr = addr
        self.num_lines = num_lines
        self.num_columns = num_columns
        self.backlight = self.BACKLIGHT

        # LCD startup steps
        utime.sleep_ms(50)
        self.hal_write_init_nibble(0x03)
        utime.sleep_ms(5)
        self.hal_write_init_nibble(0x03)
        utime.sleep_ms(1)
        self.hal_write_init_nibble(0x03)
        utime.sleep_ms(1)
        self.hal_write_init_nibble(0x02)
        utime.sleep_ms(1)

        # turn on display and clear it
        self.write_command(self.LCD_FUNCTION | self.FUNCTION_2LINES | self.FUNCTION_4BIT | self.FUNCTION_5X8DOTS)
        self.write_command(self.LCD_DISPLAY_CTRL | self.DISPLAY_ON | self.CURSOR_OFF | self.BLINK_OFF)
        self.write_command(self.LCD_CLR)
        utime.sleep_ms(2)
        self.write_command(self.LCD_ENTRY_MODE | self.ENTRY_LEFT | self.ENTRY_SHIFT_DECREMENT)
        utime.sleep_ms(1)

    # send first setup data to LCD
    def hal_write_init_nibble(self, nibble):
        byte = ((nibble & 0x0F) << 4) | self.backlight
        self.i2c.writeto(self.addr, bytes([byte | self.ENABLE]))
        utime.sleep_us(1)
        self.i2c.writeto(self.addr, bytes([byte & ~self.ENABLE]))
        utime.sleep_us(50)

    # send one full byte to LCD
    def hal_write_byte(self, value, rs):
        high = (value & 0xF0) | self.backlight | rs
        low = ((value << 4) & 0xF0) | self.backlight | rs

        # send upper 4 bits
        self.i2c.writeto(self.addr, bytes([high | self.ENABLE]))
        utime.sleep_us(1)
        self.i2c.writeto(self.addr, bytes([high & ~self.ENABLE]))
        utime.sleep_us(50)

        # send lower 4 bits
        self.i2c.writeto(self.addr, bytes([low | self.ENABLE]))
        utime.sleep_us(1)
        self.i2c.writeto(self.addr, bytes([low & ~self.ENABLE]))
        utime.sleep_us(50)

    # send LCD command
    def write_command(self, cmd):
        self.hal_write_byte(cmd, 0)

    # send one character to LCD
    def write_data(self, data):
        self.hal_write_byte(data, self.REGISTER_SELECT)

    # clear LCD screen
    def clear(self):
        self.write_command(self.LCD_CLR)
        utime.sleep_ms(2)

    # move cursor to chosen spot
    def move_to(self, col, row):
        row_offsets = [0x00, 0x40]
        self.write_command(self.LCD_SET_DDRAM | (col + row_offsets[row]))

    # print full string on LCD
    def putstr(self, string):
        for char in string:
            self.write_data(ord(char))

# button setup
# released = 1
# pressed = 0
button = Pin(14, Pin.IN, Pin.PULL_UP)

# passive buzzer on GP15
buzzer = PWM(Pin(15))
buzzer.duty_u16(0)  # buzzer starts off

# LCD uses I2C on GP0 and GP1
i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=400000)
devices = i2c.scan()

# check if LCD was found
if len(devices) == 0:
    print("No I2C LCD found")
    lcd = None
else:
    lcd_addr = devices[0]
    print("LCD found at address:", lcd_addr)
    lcd = I2cLcd(i2c, lcd_addr, 2, 16)

# print text to shell and LCD
def lcd_print(line1="", line2=""):
    print(line1)
    print(line2)
    if lcd is not None:
        lcd.clear()  # erase old text
        lcd.move_to(0, 0)
        lcd.putstr(line1[:16])  # top row
        lcd.move_to(0, 1)
        lcd.putstr(line2[:16])  # bottom row

# play short tone on buzzer
def beep(ms=200, freq=1000):
    buzzer.freq(freq)          # set pitch
    buzzer.duty_u16(30000)     # turn buzzer on
    utime.sleep_ms(ms)         # keep sound on
    buzzer.duty_u16(0)         # turn buzzer off

# wait until button is pressed
def wait_for_press():
    while button.value() == 1:   # 1 means not pressed
        utime.sleep_ms(1)

# wait until button goes back to released
def wait_for_release():
    while button.value() == 0:   # 0 means pressed
        utime.sleep_ms(1)

# test system at start
def startup_test():
    lcd_print("System starting", "Please wait")
    utime.sleep(1)

    # test buzzer with 2 beeps
    lcd_print("Testing buzzer", "")
    beep(200, 1000)
    utime.sleep_ms(500)
    beep(200, 1200)
    utime.sleep(1)

    # ask user to press button once
    lcd_print("Press button", "to test input")
    wait_for_press()
    lcd_print("Button works!", "")
    utime.sleep(1)
    wait_for_release()

# countdown before starting trials
def countdown():
    lcd_print("Get ready", "3")
    utime.sleep(1)
    lcd_print("Get ready", "2")
    utime.sleep(1)
    lcd_print("Get ready", "1")
    utime.sleep(1)

# run one reaction-time trial
def run_trial(trial_num):
    lcd_print("Trial " + str(trial_num), "Wait...")
    wait_for_release()  # make sure button is not being held

    # wait a random amount of time
    random_delay = random.uniform(1, 2)
    utime.sleep(random_delay)

    lcd_print("PRESS NOW!", "")

    # turn buzzer on and start timer
    buzzer.freq(1000)
    buzzer.duty_u16(30000)
    start_time = utime.ticks_ms()

    # wait until user presses button
    wait_for_press()

    # stop timer as soon as button is pressed
    end_time = utime.ticks_ms()
    buzzer.duty_u16(0)  # stop buzzer sound

    # find reaction time in milliseconds
    reaction_time = utime.ticks_diff(end_time, start_time)

    # show result
    lcd_print("Reaction time:", str(reaction_time) + " ms")
    print("Trial", trial_num, "=", reaction_time, "ms")

    utime.sleep(2)

    # wait for user to let go of button
    wait_for_release()

    return reaction_time

# run 5 trials and average them
def run_test_set():
    results = []

    countdown()

    # do 5 trials
    for i in range(5):
        result = run_trial(i + 1)
        results.append(result)

    # calculate average
    avg = sum(results) / len(results)

    lcd_print("Average time:", str(round(avg, 1)) + " ms")
    print("All results:", results)
    print("Average:", avg, "ms")

    utime.sleep(4)

# ask user if they want another test
def ask_restart():
    lcd_print("Press button", "new test")
    wait_for_press()
    wait_for_release()

# start by testing buzzer and button
startup_test()

# keep running forever
while True:
    run_test_set()
    ask_restart()