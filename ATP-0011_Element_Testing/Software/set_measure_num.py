#-*- coding: utf-8 -*-
#To change current measurement number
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
    ui.show_dialog("MxIO object not found. Ensure setup is complete before changing measurement number.", ui.DialogMode.warning_ok, title="MxIO object not found", message_font=Font)
    exit()

#set measurement number back to 1 if it is greater than 10
if int(io.get("Measurement Num")) > 10:
    io.update("Measurement Num", "1")

#get input from user
selection = ui.show_input_dialog("Please type a number between 1 and 10 to set you measurement num.", "",ui.DialogMode.message_ok_cancel, title="Set measurement number.", message_font=Font)

if not selection:
    ui.show_dialog(f"No change made. Measurement number is {io.get("Measurement Num")}.", ui.DialogMode.message_ok, title="No change made.", message_font=Font)
    exit()

#ensure user input is correct
while True:

    try:
        selection = int(selection)
    except:
        ui.show_dialog("Invalid input. Please select a whole number between or equal to 1 and 10", ui.DialogMode.message_ok_cancel, title="Set measurement number.", message_font=Font)
        selection = ui.show_input_dialog("Please type a number between 1 and 10 to set you measurement num.", "",ui.DialogMode.message_ok_cancel, title="Set measurement number.", message_font=Font)
        if not selection:
            ui.show_dialog(f"No change made. Measurement number is {io.get("Measurement Num")}.", ui.DialogMode.message_ok, title="No change made.", message_font=Font)
            exit()
        continue

    if selection < 1 or selection > 10:
        ui.show_dialog("Invalid input. Please select a whole number between or equal to 1 and 10", ui.DialogMode.message_ok_cancel, title="Set measurement number.", message_font=Font)
        selection = ui.show_input_dialog("Please type a number between 1 and 10 to set you measurement num.", "",ui.DialogMode.message_ok_cancel, title="Set measurement number.", message_font=Font)
        if not selection:
            ui.show_dialog(f"No change made. Measurement number is {io.get("Measurement Num")}.", ui.DialogMode.message_ok, title="No change made.", message_font=Font)
            exit()
        continue

    else:
        original_num = io.get("Measurement Num")
        io.update("Measurement Num", str(selection))
        ui.show_dialog(f"Measurement number changed from {original_num} to {selection}", ui.DialogMode.message_ok, title="Set measurement number.", message_font=Font)
        #reset measurement in progress status
        io.update("Measurement in progress", 0)
        break
