import random

import messaging
import tui

w = tui.Window(mynumber="+19136381224")
im = messaging.iMessage()
conv = im.getConversation("+19133270654")
w.setConversation("Bella", conv, "+19133270654")
while True:
    w.display(im)
    while True:
        resp = w.setKeypress()
        if resp == True:
            break
