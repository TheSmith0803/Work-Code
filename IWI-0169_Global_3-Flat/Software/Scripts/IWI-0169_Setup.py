"""
Mx user script

This script is to be used to setup Mx before performing a global 3-flat test per IWI-0169. It has user input part information and environment conditions.
It will also complete lateral calibration based on the part number the user input.

-Will Martino 5/6/24
"""

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, systemcommands
import os
from datetime import datetime 
import tkinter as tk
from tkinter import filedialog as fd

#Define Font to be used for Modal Dialogs
Font = ui.Font("tahoma", 24, ui.Font.FontStyle(3))

#Create Drop down list
PNselections = {
    0: "6024-0485-XX",
    1: "6024-0488-XX",
    2: "6024-0317-XX"
}

Endselections = {
    0: "-11",
    1: "-14",
    2: "-61",
    3: "-62",
    4: "-15",
    5: "-54"
}

#define a function for the creation of the different flats, similar to the temp and humidity function below...

#Have user define A and B flats
#Define A flat
APNselection = ui.show_dropdown_dialog("Please select Part Number of the A flat.", list(PNselections.values()), ui.DialogMode.message_ok_cancel, title="A flat Part Number", message_font=Font)
Apntype = PNselections.get(APNselection)
AEndselection = ui.show_dropdown_dialog("Please select correct version of the Part Number.", list(Endselections.values()), ui.DialogMode.message_ok_cancel, title="A flat Part Number", message_font=Font)
Aend = Endselections.get(AEndselection)
Apn = Apntype[:9] + Aend
Asn = ui.show_input_dialog("Please enter Serial Number of the A flat.", "", ui.DialogMode.message_ok_cancel, title="A flat Serial Number", message_font=Font)
#Define B flat
BPNselection = ui.show_dropdown_dialog("Please select Part Number of the B flat.", list(PNselections.values()), ui.DialogMode.message_ok_cancel, title="B flat Part Number", message_font=Font)
Bpntype = PNselections.get(BPNselection)
BEndselection = ui.show_dropdown_dialog("Please select correct version of the Part Number.", list(Endselections.values()), ui.DialogMode.message_ok_cancel, title="B flat Part Number", message_font=Font)
Bend = Endselections.get(BEndselection)
Bpn = Bpntype[:9] + Bend
Bsn = ui.show_input_dialog("Please enter Serial Number of the B flat.", "", ui.DialogMode.message_ok_cancel, title="B flat Serial Number", message_font=Font)
#Define C flat
CPNselection = ui.show_dropdown_dialog("Please select Part Number of the C flat.", list(PNselections.values()), ui.DialogMode.message_ok_cancel, title="C flat Part Number", message_font=Font)
Cpntype = PNselections.get(CPNselection)
CEndselection = ui.show_dropdown_dialog("Please select correct version of the Part Number.", list(Endselections.values()), ui.DialogMode.message_ok_cancel, title="C flat Part Number", message_font=Font)
Cend = Endselections.get(CEndselection)
Cpn = Cpntype[:9] + Cend
Csn = ui.show_input_dialog("Please enter Serial Number of the C flat.", "", ui.DialogMode.message_ok_cancel, title="C flat Serial Number", message_font=Font)


#Have User Input Environmental Conditions
def get_float(prompt, Title):
    while True:
        try:
            value = float(ui.show_input_dialog(prompt, "", ui.DialogMode.message_ok_cancel, title=Title, message_font=Font))
            return value
        except:
            alert = ui.show_dialog("Invalid input, please input a number.", ui.DialogMode.message_ok_cancel, title="Error!", message_font=Font)
            if not alert:  #if user closes dialog, exit script
                exit()

Temp = get_float("Please enter the current temperature in degrees Celsius.", "Temperature")
Humidity = get_float("Please enter the current level of humidity.", "Humidity")
        
#Get Full Aperture size based on selected Apn. This is used for lateral calibration
#Some more if-elif statements needed if more part numbers to be added -- for Brain
FA = 0
if (APNselection == 0):
    FA = 101.6
else:
    FA = 152.4

#Set environmental conditions
mx.set_control_number(("Environmental", "Relative Humidity"), Humidity, unit=Units.Percent)
mx.set_control_number(("Environmental", "Temperature"), Temp, unit=Units.Celsius)

#Set phase averages
mx.set_control_number(("Instrument", "Measurement Setup", "Number Averages"), 3)

#Set surface processing for setup purposes, NO MASKING!
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), False)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Filter Type"), "Convolution")
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Convolution Filter"), "Low Pass")
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Convolution Type"), "Average")
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Convolution Size"), "3")
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), False)

#Take measurement
instrument.measure()

#Set lateral resolution
Size = mx.get_result_number(("Analysis", "Surface", "Size X"), unit=Units.Pixels)
Resolution = FA / Size
instrument.set_cam_res(Resolution ,unit=Units.MilliMeters)

#Take measurement to activate lateral resolution
instrument.measure()

#Get instrument information
InstType = instrument.get_system_type_name()
InstSN = instrument.get_system_serial_number()
Software = mx.get_attribute_string(("System", "Info", "Software Name"))
V = mx.get_attribute_string(("System", "Info", "Software Version"))
OperatingSystem = systemcommands.get_os_name()
ComputerName = systemcommands.get_computer_name()

#Get user to select directory
directory_alert = ui.show_dialog("Please select the directory in which you would like to save your data...", ui.DialogMode.message_ok_cancel, title="Directory query", message_font=Font)
#tkinter stuff
window = tk.Tk()
window.wm_attributes('-topmost', 1)
window.withdraw()
#query user for data save location 
Directory = fd.askdirectory(parent=window, initialdir="", title="Select a Directory")

#create a dated folder
raw_date = str(datetime.today())
day_month = raw_date[5:10]
year_last_two = raw_date[2:4]
Date = "\\" + day_month + "-" + year_last_two
folder_step = Directory + Date + "\\"
Folder = folder_step.replace("/", "\\")
print(Folder)
if not os.path.exists(Folder):
    os.makedirs(Folder, exist_ok=True)
    open_network = Folder

#Set test information as part information to display
mx.set_control_string(("Instrument", "Measurement Setup", "Info", "Part Number"), Apn)
mx.set_control_string(("System", "Info", "Part Serial Number"), Asn)

#variables for making description
four = '4"'
six = '6"'
ultra = " 4% ULTRAFLAT"
dyna = " DYNAFLECT"

#conditional statement to build string for description
if Apn == "6024-0485-11":
    mx.set_control_string(("System", "Info", "Part Description"), four + ultra)
elif Apn == "6024-0488-11":
    mx.set_control_string(("System", "Info", "Part Description"), six + ultra)
elif Apn == "6024-0485-14":
    mx.set_control_string(("System", "Info", "Part Description"), four + dyna)
elif Apn == "6024-0488-14":
    mx.set_control_string(("System", "Info", "Part Description"), six + dyna)
else:
    mx.set_control_string(("System", "Info", "Part Description"), "Calibration in process")

instrument.measure()

#Create ReadMe text file describing the measurement setup
ReadMe = Folder + "ReadMe.txt"
with open(ReadMe, "w+") as W:
    W.write("Global 3-Flat Calibration per IWI-0169, " + str(datetime.today()) + ", " + InstType + " sn" + InstSN + ", " + Software + " v" + V + "," + ComputerName + "," + OperatingSystem + "\n")
    W.write("A = " + Apn + ", sn" + Asn + "\n")
    W.write("B = " + Bpn + ", sn" + Bsn + "\n")
    W.write("C = " + Cpn + ", sn" + Csn + "\n")

#Show the Data Center
ui.get_tab("Analysis").get_group("Custom").get_container("Data Center").show()
mx.set_annotation(("Annotations", "Directory:"), Folder)
mx.set_annotation(("Annotations", "Setup Status:"), "Setup is complete. Proceed to measurements.")
mx.set_annotation(("Annotations", "Current Cavity:"), 'Press "Measure Cavity" when ready.')
mx.set_annotation(("Annotations", "AC R1:"), "Take Measurement")
mx.set_annotation(("Annotations", "AC R2:"), "Take Measurement")
mx.set_annotation(("Annotations", "AC R3:"), "Take Measurement")
mx.set_annotation(("Annotations", "AC R4:"), "Take Measurement")
mx.set_annotation(("Annotations", "AC R5:"), "Take Measurement")
mx.set_annotation(("Annotations", "AB:"), "Take Measurement")
mx.set_annotation(("Annotations", "BC R5:"), "Take Measurement")
