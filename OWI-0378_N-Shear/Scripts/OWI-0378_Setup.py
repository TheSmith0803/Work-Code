"""
Mx user script

This script is to be used to setup Mx before performing an N-Shear test per OWI-0378. It has user input part information and environment conditions.
It will also complete lateral calibration based on the part number the user input. It will also create the cal.txt file and save it in the folder where data
will be stored.

Prerequisites:
    1. Transmission sphere and reference sphere settled and at properly aligned.
    2. Fiducials picked out.

-Will Martino 4/23/24
"""

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, systemcommands
import shutil
import os

#Define Font to be used for Modal Dialogs
Font = ui.Font("tahoma", 24, ui.Font.FontStyle(3))

#Create Drop down lists to get Part Number
PNselections = {
    0: "6024-0399-XX",
    1: "6024-0404-XX",
    2: "6024-0405-XX",
    3: "6024-0410-XX",
    4: "6024-0413-XX",
    5: "6024-0414-XX",
    6: "6024-0417-XX",
    7: "SER Part"
}

Endselections = {
    0: "-11",
    1: "-13",
    2: "-14",
    3: "-15",
    4: "-61",
    5: "-62"
}

#Have user input part number and serial number
PNselection = ui.show_dropdown_dialog("Please select Part Number of TS under test.", list(PNselections.values()), ui.DialogMode.message_ok_cancel, message_font=Font)
PNtype = PNselections.get(PNselection)

#conditional in case of SER parts
if (PNselection != 7):
    Endselection = ui.show_dropdown_dialog("Please select the correct version of the Part Numbers.", list(Endselections.values()), ui.DialogMode.message_ok_cancel, message_font=Font)
    PNend = Endselections.get(Endselection)
    PN = PNtype[:9] + PNend
else:
    pass

SN = ui.show_input_dialog("Please enter Serial Number of the TS.", "", ui.DialogMode.message_ok_cancel, message_font=Font)

#Have User Input Environmental Conditions
Temp = float(ui.show_input_dialog("Please enter the current temperature in degrees Celsius.", "", ui.DialogMode.message_ok_cancel, title="Temperature", message_font=Font))
Humidity = float(ui.show_input_dialog("Please enter the current level of humidity.", "", ui.DialogMode.message_ok_cancel, title="Humidity", message_font=Font))


#Get Full Aperture size based on selected part number. This is used for lateral calibration
FA = 0
if (PNselection == 0):
    FA = 90.72
    CA = 90.3
    CAstring = str(CA)
    mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
elif (PNselection == 1):
    FA = 97.56
    CA = 96
    CAstring = str(CA)
    mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
elif (PNselection == 2):
    FA = 146.7
    CA = 145.1
    CAstring = str(CA)
    mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
elif (PNselection == 3):
    FA = 98.33
    CA = 97.1
    CAstring = str(CA)
    mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
elif (PNselection == 4):
    FA = 140.9
    CA = 135.9
    CAstring = str(CA)
    mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
elif (PNselection == 5):
    FA = 133.6
    CA = 131.8
    CAstring = str(CA)
    mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
elif (PNselection == 6):
    FA = 145.0
    CA = 143.8
    CAstring = str(CA)
    mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
elif (PNselection == 7):
    PN = ui.show_input_dialog("Please enter the SER part number of the TS.", "", ui.DialogMode.message_ok_cancel, message_font=Font)
    FA = float(ui.show_input_dialog("Please enter the FA diameter in mm.", "", ui.DialogMode.message_ok_cancel, message_font=Font))
    CA = float(ui.show_input_dialog("Please enter the CA diameter in mm.", "", ui.DialogMode.message_ok_cancel, message_font=Font))
    CAstring = str(CA)
    mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)

#Set environmental conditions
mx.set_control_number(("Environmental", "Relative Humidity"), Humidity, unit=Units.Percent)
mx.set_control_number(("Environmental", "Temperature"), Temp, unit=Units.Celsius)

#Set part information
mx.set_control_string(("Instrument", "Measurement Setup", "Info", "Part Number"), PN)
mx.set_control_string(("System", "Info", "Part Serial Number"), SN)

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
instrument.set_cam_res(Resolution, unit=Units.MilliMeters)

#Take measurement to activate lateral resolution
instrument.measure()

#Get system information
CameraSize = mx.get_attribute_number(("Instrument", "Measurement Setup", "Acquisition", "Camera Width"), unit=Units.Pixels)

#Create measurement folder
Directory = r"\\ct-mid-fs09\\Optics\\OPT_SHOP\\Zygo_Standard\\"
TimeStamp = mx.get_attribute_string(("System", "Info", "Time Stamp"))
Date = ""
for i in TimeStamp:
    if i != " ":
        Date = Date + i
    else:
        break
Date = Date.replace("/","-")
Folder = Directory + PN + "\\Assembly\\" + "sn" + SN + "\\" + Date + "\\"
print(Folder)
if not os.path.exists(Folder):
    os.makedirs(Folder, exist_ok=True)
    open_network = Folder

instrument.measure()

#Get instrument information
InstType = mx.get_attribute_string(("System", "Info", "System Type"))
InstSN = mx.get_attribute_string(("System", "Info", "System Serial Number"))
Software = mx.get_attribute_string(("System", "Info", "Software Name"))
V = mx.get_attribute_string(("System", "Info", "Software Version"))

#Copy cal_Template.txt file to Part folder and change name
Template = r"\\ct-mid-fs09\\Optics\\OPT_SHOP\\Zygo_Standard\\OWI-0378\\cal_Template.txt"
calTemplate = Folder + "cal_template.txt"
cal = Folder + "cal.txt"
if not os.path.exists(cal):
    shutil.copy(Template, Folder)
    os.rename(calTemplate, Folder + "cal.txt")

#Read cal.txt and store in variable "Info" in order to edit text
with open(cal, "r") as C:
    Info = C.read()

#Edit cal.txt file with part and test information
Info = Info.replace("InFolder", Folder + "Data")
Info = Info.replace("OutFolder", Folder + "Calc")
Info = Info.replace("SizeX", str(CameraSize))
Info = Info.replace("Info", Date + ", " + InstType + " sn" + InstSN + ", " + Software + " v" + V)
for i in range(6):
    Info = Info.replace(f"R{i}_FileName", "sn" + SN + f"_R{i}")
Info = Info.replace("R5s_FileName", "sn" + SN + "_R5s")
with open(cal, "w+") as C:
    C.write(Info)
    C.close()

#Show the Data Center
ui.get_tab("Analysis").get_group("Custom").get_container("Data Center").show()
mx.set_annotation(("Annotations", "Directory:"), Folder)
mx.set_annotation(("Annotations", "Setup Status:"), "Setup is complete. Proceed to measurements.")
mx.set_annotation(("Annotations", "Current Cavity:"), 'Press "Measure Cavity" when ready.')
mx.set_annotation(("Annotations", "R1:"), "Take Measurement")
mx.set_annotation(("Annotations", "R2:"), "Take Measurement")
mx.set_annotation(("Annotations", "R3:"), "Take Measurement")
mx.set_annotation(("Annotations", "R4:"), "Take Measurement")
mx.set_annotation(("Annotations", "R5:"), "Take Measurement")
mx.set_annotation(("Annotations", "Shear:"), "Take Measurement")