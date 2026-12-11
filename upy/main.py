from hw import * # getting all the things from the hardware module so we can access them easily
import network
import sys, os, select

buttons.cb_state = True

# showing the "cutie" image on startup
show_compressed(cutie_c)

# Just disable all WiFi
#STA setup
sta = network.WLAN(network.STA_IF)
sta.active(False)
ap = network.WLAN(network.AP_IF)
ap.active(False)

#####################
# start of the script
#####################

np = get_neopixels(1) # only one Neopixel connected - increase the number if you have more

"""
# waiting for "up" button
np[0] = (127, 0, 0)
np.write()
lcd.fill_rect(3, 3, 3+8*21, 3+8, 0)
lcd.text("press up", 3, 3)
lcd.show()
while not buttons.up:
    buttons.update()

# waiting for "right" button
np[0] = (127, 127, 0)
np.write()
lcd.fill_rect(3, 3, 3+8*len("press_up"), 3+8, 0) # quickly overwrite last message
# default font characters are 8 pixels tall and 8 pixels wide
# so, we need to clean a space that's 8 pixels tall and 8*len(last_text) pixels wide
lcd.text("press right", 3, 3)
lcd.show()
while not buttons.right:
    buttons.update()

# waiting for "down" button
np[0] = (0, 127, 0)
np.write()
lcd.fill_rect(3, 3, 3+8*len("press right"), 3+8, 0)
lcd.text("press down", 3, 3)
lcd.show()
while not buttons.down:
    buttons.update()

# waiting for "left" button
np[0] = (0, 0, 127)
np.write()
lcd.fill_rect(3, 3, 3+8*len("press down"), 3+8, 0)
lcd.text("press left", 3, 3)
lcd.show()
while not buttons.left:
    buttons.update()

# button pressed, clearing last message
lcd.fill_rect(3, 3, 3+8*10, 3+8, 0)
lcd.show()

"""

# buttons.cb = {"left":schroedinger, "right":caramelldansen, "up":lambda: show_compressed(cutie_c), "down":lambda: show_compressed(dead_c)}

def button_test():
    # call this function from REPL to test your buttons' reaction time and debouncing
    # adjust buttons.debounce_time up or down accordingly
    # lower debounce time - quicker reaction to repeated keypresses
    # higher debounce time - bigger chance of button bounce
    buttons.cb = {"left":lambda x: print("left", x),
                  "right":lambda x: print("right", x),
                  "enter":lambda x: print("enter", x),
                  "up":lambda x: print("up", x),
                  "down":lambda x: print("down", x)}
    while True:
        buttons.update()

buttons.cb = {"left":lambda x: print("Blu" if x else "Bld"),
              "right":lambda x: print("Bru" if x else "Brd"),
              "enter":lambda x: print("Beu" if x else "Bed"),
              "up":lambda x: print("Buu" if x else "Bud"),
              "down":lambda x: print("Bdu" if x else "Bdd")}

spoll = select.poll()
spoll.register(sys.stdin, select.POLLIN)

# state machine-ish
state = 0

display_input = False
last_newline = True

display_length = int(128*64//8)
#display_length = 8

data = []

sleep(1)

buttons.update()
if buttons.values["right"] == True:
    # fw update mode
    show_compressed(nyaa_c)
    while True:
        sleep(1)

# point of no ctrl-c
import micropython
micropython.kbd_intr(-1)

while True:
        buttons.update()
        while spoll.poll(0):
            byte = sys.stdin.buffer.read(1)
            #print(byte, data, display_input, last_newline) # dbg
            if last_newline:
                # command input
                if byte == b"D":
                    display_input = True
                elif byte == b"V":
                    print("V1")
                elif byte != b"\r":
                    print(f"Unknown command {repr(data)}")
                data = []
            data.append(byte)
            last_newline = (byte == b"\r" and not display_input)
            if display_input and len(data) >= display_length+1:
                # data is display bytes of sufficient length!
                #print(repr(b"".join(data[1:][:display_length])))
                data = b"".join(data[1:][:display_length])
                #print(byte, data, display_input, last_newline) # dbg
                show_uncompressed(bytearray(data), fb_width=128)
                display_input = False
                data = []

