"""
Mx user script

This script is to be used after a 3-flat test was performed per IWI-0169. This will setup and measure additional flats against a calibrated C flat after initial calibration is performed.

Prerequisites:
    1. Perform a complete 3-Flat test per IWI-0169.
    2. C flat (fiduciualized rotary flat) has remained in its final position from original calibration.
"""

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, systemcommands
import os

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
    4: "-15"
}

#Have user define the A flat
PNselection = ui.show_dropdown_dialog("Please select Part Number of the A flat.", list(PNselections.values()), ui.DialogMode.message_ok_cancel, title="A flat Part Number", message_font=Font)
PNtype = PNselections.get(PNselection)
Endselection = ui.show_dropdown_dialog("Please select correct version of the Part Number.", list(Endselections.values()), ui.DialogMode.message_ok_cancel, title="A flat Part Number", message_font=Font)
end = Endselections.get(Endselection)
PN = PNtype[:9] + end
SN = ui.show_input_dialog("Please enter Serial Number of the A flat.", "", ui.DialogMode.message_ok_cancel, title="A flat Serial Number", message_font=Font)

#Have User Input Environmental Conditions
Temp = float(ui.show_input_dialog("Please enter the current temperature in degrees Celsius.", "", ui.DialogMode.message_ok_cancel, title="Temperature", message_font=Font))
Humidity = float(ui.show_input_dialog("Please enter the current level of humidity.", "", ui.DialogMode.message_ok_cancel, title="Humidity", message_font=Font))

#Use given inputs to set information
mx.set_control_string(("Instrument", "Measurement Setup", "Info", "Part Number"), PN)
mx.set_control_string(("System", "Info", "Part Serial Number"), SN)
mx.set_control_number(("Environmental", "Relative Humidity"), Humidity, unit=Units.Percent)
mx.set_control_number(("Environmental", "Temperature"), Temp, unit=Units.Celsius)

#Get Full Aperture size based on selected Apn. This is used for lateral calibration
FA = 0
if (PNselection == 0):
    FA = 101.6
else:
    FA = 152.4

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

#Create file name for data storage
Directory = r"\\ct-mid-fs09\\Optics\\OPT_SHOP\\Zygo_Standard\\"
TimeStamp = mx.get_attribute_string(("System", "Info", "Time Stamp"))
Time = TimeStamp[:9]
Date = Time.replace("/","-")
Folder = Directory  + PN + "\\Assembly\\" + SN + "\\" + Date +"\\"
if not os.path.exists(Folder):
    os.makedirs(Folder, exist_ok=True)
    open_network = Folder

#Update ReadMe txt file of original calibration
Location = mx.get_annotation(("Annotations", "Directory:"))
ReadMe = Location + "\\ReadMe.txt"
with open(ReadMe, "r")as W:
    W.seek(0)
    File = W.readlines()
    Line = File[-1]
    Letter = Line[0]
    NextLetter = chr(ord(Letter) + 1)


with open(ReadMe, "a") as W:
    W.write(NextLetter + " = " + PN + ", " + SN + "\n")

#Set annotation for current measurement
mx.set_annotation(("Annotations", "Current Cavity:"), "Extra Flat, " + Letter)

#Ensure only Piston and Tilt are removed
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Fringe Order"), 'Twelfth')
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 0 0"), True)
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 1 1"), True)
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 1 -1"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Polynomial"), 'Zernike Fringe')
ZFROrder = ('0 0', '1 1', '1 -1', '2 0', '2 2', '2 -2', '3 1', '3 -1', '4 0', '3 3', '3 -3', '4 2', '4 -2', '5 1', '5 -1', '6 0', '4 4', '4 -4', '5 3', '5 -3', '6 2', '6 -2', '7 1', '7 -1', '8 0', '5 5', '5 -5', '6 4', '6 -4', '7 3', '7 -3', '8 2', '8 -2', '9 1', '9 -1', '10 0', '12 0')
for order in enumerate(ZFROrder[3:]):
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove {}".format(order[1])), False)
mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Fringe Order"), 'Fourth')

#Set remaining surface processing steps
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), True)
mx.set_control_number(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter %"), 98.5, unit=Units.Percent)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Filter Type"), "Convolution")
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Convolution Filter"), "Low Pass")
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Convolution Type"), "Average")
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Convolution Size"), "3")
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Data Fill (1)", "Fill Type"), "Fill All Voids")
mx.set_control_string(("Analysis", "Surface Data Processing", "Data Fill (1)", "Fit Type"), "Cylinder")

#Set Phase Averages for Measurement
mx.set_control_number(("Instrument", "Measurement Setup", "Number Averages"), 64)

#Measure and save data 10 times
x = 0
y = 1
List = []
for _ in range(10):
    #instrument.measure()
    mx.set_annotation(("Annotations", "Measurement Status:"), "Currently taking measurement " + y)
    x += 1
    FileName = (Folder + "sn" + SN + "_" + str(x) + ".datx")
    mx.save_data(FileName)
    List += [FileName]
    y += 1

#Load and Average Data
mx.load_and_average_data(List, 100)

#Save unprocessed data
mx.save_data(Folder + "sn" + SN + "_FA.datx")

#Save the processed data
Plot = ui.get_control(("Analysis", "Custom", "Data Center", "Surface"))
Plot.save_data(Folder + "sn" + SN + "_CA.datx")

#Return Surface Processing to normal
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), False)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), True)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)

#Set Phase Averages for Alignment
mx.set_control_number(("Instrument", "Measurement Setup", "Number Averages"), 3)

#Notify of completion
ui.show_dialog("Measurement is complete.", ui.DialogMode.message_ok, message_font=Font)