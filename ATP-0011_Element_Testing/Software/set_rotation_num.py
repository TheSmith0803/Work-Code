#-*- coding: utf-8 -*-
#To change current rotation number
#Written by Ethan Smith

from zygo import mx, ui
import os
from MxIO import *

Font = ui.Font("tahoma", 20, ui.Font.FontStyle(3))
#ui.show_dialog("Wassap yo", ui.DialogMode.message_ok, title="Heyo.", message_font=Font)

#get working directory
with open("lastwd.txt", "r") as wd:
    working_directory = wd.readline()
    wd.close()

#make string with test.txt
text_file = working_directory + "test.txt"

#link MxIO object
if os.path.exists(text_file):
    io = MxIO(text_file)
else:
    ui.show_dialog("MxIO object not found. Ensure setup is complete before changing rotation number.", ui.DialogMode.warning_ok, title="MxIO object not found", message_font=Font)
    exit()

if int(io.get("Rotation Query")) == 0:
    ui.show_dialog("Rotations are not currently enabled.", ui.DialogMode.warning_ok, title="Rotations not enabled", message_font=Font)
    exit()

    #get input from user
selection = ui.show_input_dialog(f"Please type a number between 1 and {io.get("Rotation Amt")} to set you rotation num.", "",ui.DialogMode.message_ok_cancel, title="Set rotation number.", message_font=Font)

if not selection:
    ui.show_dialog(f"No change made. Rotation number is {io.get("Rotation Num")}.", ui.DialogMode.message_ok, title="No change made.", message_font=Font)
    exit()

#ensure user input is correct
while True:

    try:
        selection = int(selection)
    except:
        ui.show_dialog(f"Invalid input. Please select a whole number between or equal to 1 and {io.get("Rotation Amt")}", ui.DialogMode.message_ok_cancel, title="Set rotation number.", message_font=Font)
        selection = ui.show_input_dialog(f"Please type a number between 1 and {io.get("Rotation Amt")} to set you rotation num.", "",ui.DialogMode.message_ok_cancel, title="Set rotation number.", message_font=Font)
        if not selection:
            ui.show_dialog(f"No change made. Rotation number is {io.get("Rotation Num")}.", ui.DialogMode.message_ok, title="No change made.", message_font=Font)
            exit()
        continue

    if selection < 1 or selection > 5:
        ui.show_dialog(f"Invalid input. Please select a whole number between or equal to 1 and {io.get("Rotation Amt")}", ui.DialogMode.message_ok_cancel, title="Set rotation number.", message_font=Font)
        selection = ui.show_input_dialog(f"Please type a number between 1 and {io.get("Rotation Amt")} to set you rotation num.", "",ui.DialogMode.message_ok_cancel, title="Set rotation number.", message_font=Font)
        if not selection:
            ui.show_dialog(f"No change made. Rotation number is {io.get("Rotation Num")}.", ui.DialogMode.message_ok, title="No change made.", message_font=Font)
            exit()
        continue

    else:
        original_num = io.get("Rotation Num")
        io.update("Rotation Num", str(selection))
        ui.show_dialog(f"Rotation number changed from {original_num} to {selection}", ui.DialogMode.message_ok, title="Set rotation number.", message_font=Font)
        break
