import curses
import os
import sys
import termios
import tty
from asyncio.unix_events import SelectorEventLoop
from re import T
from threading import ExceptHookArgs

import pynput


class Window:
    def __init__(self, mynumber="none") -> None:
        self.state = "chat"
        self.width = os.get_terminal_size().columns
        self.height = os.get_terminal_size().lines
        self.talkingTo = "N/A"
        self.convHistory = []
        self.convIndex = 0
        self.mode = "NORMAL"
        self.textBuffer = ""
        self.unsavedWork = False
        self.talkingToPhoneNumber = ""
        self.previousMode = ""
        self.mynumber = mynumber

    def processCommand(self):
        command = self.textBuffer[1:]
        self.textBuffer = ""
        if command == "u":
            self.setConversation(
                self.talkingTo,
                self.im.getConversation(self.talkingToPhoneNumber),
                self.talkingToPhoneNumber,
            )
        if (
            command == "who"
            or command == "whoami"
            or command == "whoisthey"
            or command == "whoarethey"
            or command == "huh"
        ):
            input(
                self.mynumber
                + " talking to "
                + self.talkingTo
                + " ("
                + self.talkingToPhoneNumber
                + ")"
            )
        if command == "q":
            if self.unsavedWork:
                input("No write since last change (add ! to override)")
            else:
                sys.exit(0)
        if command == "q!":
            sys.exit(0)
        if command == "w":
            print(self.textBuffer)
            self.im.sendMessage(self.talkingToPhoneNumber, self.textBuffer)

            self.unsavedWork = False
        if command == "version":
            print("VERSION 0.1 -- written by lucas frias", end="")
            input("")
        self.setMode("NORMAL")

    def setConversation(self, contactName, history, talkingTophoneNumber, startfrom=0):
        self.talkingTo = contactName
        self.history = history
        self.convIndex = startfrom
        self.char = ""
        self.mode = "NORMAL"
        self.textBuffer = ""
        self.commandModeEscapeOnce = False
        input(talkingTophoneNumber)
        self.talkingTophoneNumber = talkingTophoneNumber
        input(self.talkingToPhoneNumber)

    def getCh(self, key):
        if key == Key.esc:
            self.char = "esc"
        if key == Key.shift:
            self.char = "shift"
        if key == Key.space:
            self.char = "space"
        else:
            self.char = key.char
        return True

    def display(self, im):
        self.im = im
        if self.state == "chat":
            os.system("clear")
            print("-" * self.width)
            print("| " + self.talkingTo + " |")
            print("--" + ("-" * len(self.talkingTo)) + "--")
            remainingRows = self.height - 3 - 2
            messageHistory = []

            for i in range(0, remainingRows):
                offsetstart = (-5 * (self.convIndex)) - 1
                if self.history[offsetstart - i][-1] == 0:  # denotes foreign sender
                    messageHistory.append(
                        "~ ("
                        + str(
                            im.contacts[self.history[offsetstart - i][0]]
                            + ") - "
                            + self.history[offsetstart - i][1]
                        )
                    )
                else:  # deotes it's you
                    messageHistory.append(
                        "~"
                        + (
                            (self.width - len(self.history[offsetstart - i][1]) - 10)
                            * " "
                        )
                        + self.history[offsetstart - i][1]
                        + ": (you)"
                    )
            messageHistory.reverse()
            for message in messageHistory:
                print(message)
            if self.mode != "NORMAL" and self.mode != "COMMAND":
                print("--" + self.mode + "--")
            if self.mode == "COMMAND" or self.mode == "INSERT":
                print(self.textBuffer, end="", flush=True)
            if self.previousMode == "INSERT":
                print("(Not Sent) you: " + self.textBuffer)

    def getch(self):
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch

    def setMode(self, mode):
        self.previousMode = self.mode
        # handle insert >> normal
        if self.previousMode == "INSERT":
            self.unsavedWork = True
        self.mode = mode

    def setKeypress(self):
        ch = self.getch()
        # handle command mode for normal
        if self.mode == "COMMAND" or self.mode == "INSERT":
            if ch == "\r":
                if self.mode == "COMMAND":
                    self.processCommand()
                if self.mode == "INSERT":
                    pass
            if ch == "\x1b":
                if self.mode == "INSERT":
                    self.setMode("NORMAL")  # just break immediately
                if self.commandModeEscapeOnce == True:
                    self.setMode("NORMAL")
                    self.commandModeEscapeOnce = False
                else:
                    self.commandModeEscapeOnce = True
            if ch == "\x7f":
                self.textBuffer = self.textBuffer[:-1]
                if len(self.textBuffer) == 0 and self.mode == "COMMAND":
                    self.setMode("NORMAL")  # deleted whole command
                elif len(self.textBuffer) == 0:
                    self.textBuffer = ""
            else:
                self.textBuffer = self.textBuffer + ch
                self.textBuffer = self.textBuffer.replace("\n", "")
        else:
            if ch == "\x1b":
                self.previousMode = self.mode
                self.setMode("NORMAL")
            elif ch == "i" and self.mode == "NORMAL":
                self.setMode("INSERT")
                if ":" in self.textBuffer:
                    self.textBuffer = ""
            elif ch == ":":
                self.setMode("COMMAND")
                self.textBuffer = ":"
            else:
                return False
        return True
