#written by Ethan Smith
#simple script to manually set the measurement count if necessary

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, systemcommands

#set font
Font = ui.Font("tahoma", 24, ui.Font.FontStyle(3))

#get measurement num annotation
measurement_num = mx.get_annotation(("Annotations", "Measurement Number"))

#get input from the user
user_input = ui.show_input_dialog(f"Please enter a single digit 1 to 25 (current measurement is {measurement_num})",
                                   "", ui.DialogMode.message_ok_cancel, message_font=Font)

#check if no input was given and exit the script
if user_input == "":
    ui.show_dialog(f"No input was given. Current measurement number is {measurement_num}.", ui.DialogMode.message_ok, message_font=Font)
    exit()

#confirm that input is indeed an int
while True:
    #try to change to int
    try:
        user_input = int(user_input)
    #if not int, prompt user again
    except ValueError:
        ui.show_dialog("Invalid input. Please enter a whole number between 1 and 25.", ui.DialogMode.message_ok, message_font=Font)
        user_input = ui.show_input_dialog("Please enter a whole number 1 to 25", "", ui.DialogMode.message_ok_cancel, message_font=Font)
        continue
    
    #check that int is between 1 - 25
    if user_input < 1 or user_input > 25:
        ui.show_dialog("Invalid input. Please enter a whole number between 1 and 25.", ui.DialogMode.message_ok, message_font=Font)
        user_input = ui.show_input_dialog("Please enter a whole number 1 to 25", "", ui.DialogMode.message_ok_cancel, message_font=Font)
        continue
    #set the new annotation, and display the new measurement num
    else:
        mx.set_annotation(("Annotations", "Measurement Number"), str(user_input))
        measurement_num = mx.get_annotation(("Annotations", "Measurement Number"))
        display_measureNum = ui.show_dialog(f"New measurement number is {measurement_num}", ui.DialogMode.message_ok, message_font=Font)
        break
    