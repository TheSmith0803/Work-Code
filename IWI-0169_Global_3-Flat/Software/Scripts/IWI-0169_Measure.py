"""
Mx user script

This script is to be used to take measurments when performing a global 3-flat test per IWI-0169. It will create the folder for data storage, take the measurement,
save all the data files, load and average the data files then save the final data file for the measurment. It has standardized file names that will be used
for the final data analysis.

Prerequisites:
    1. Fiducials must be picked out
    2. Measurement setup must be performed
        -Part information input
        -Environment conditions input
        -Lateral calibration

-Will Martino 5/6/24
"""

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, systemcommands
import os
import time

#Show the Data Center
ui.get_tab("Analysis").get_group("Custom").get_container("Data Center").show()

#Dropdown menu to select the cavity being measured
selections = {
    0: "AC R1, 0 degrees",
    1: "AC R2, 72 degrees",
    2: "AC R3, 144 degrees",
    3: "AC R4, 216 degrees",
    4: "AC R5, 288 degrees",
    5: "AB",
    6: "BC R5, 288 degrees",
    7: "Extra Flat"
}
Font = ui.Font("tahoma", 24, ui.Font.FontStyle(3))
Cavity = ui.show_dropdown_dialog("Select the current cavity.", list(selections.values()), ui.DialogMode.message_ok_cancel, message_font=Font)

#Set Annotation for Current Cavity 
Annotate = selections.get(Cavity) + "."
mx.set_annotation(("Annotations", "Current Cavity:"), Annotate)

#Create suffix for file naming later, based on selection from dropdown
suffix = ""
name = ""
if Cavity == 0:
    suffix = "AC_R1"
    name = "AC R1:"
elif Cavity == 1:
    suffix = "AC_R2"
    name = "AC R2:"
elif Cavity == 2:
    suffix = "AC_R3"
    name = "AC R3:"
elif Cavity == 3:
    suffix = "AC_R4"
    name = "AC R4:"
elif Cavity == 4:
    suffix = "AC_R5"
    name = "AC R5:"
elif Cavity == 5:
    suffix = "AB"
    name = "AB:"
elif Cavity == 6:
    suffix = "BC"
    name = "BC R5:"
#Create folder for data storage
Directory = mx.get_annotation(("Annotations", "Directory:"))
Folder = Directory + "\\Data\\"
if not os.path.exists(Folder):
    os.makedirs(Folder, exist_ok=True)
    open_network = Folder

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

#Make sure instrument is in Ring mode if possible
instrument.set_ring_spot_mode("ring")

#Set Phase Averages for Measurement
mx.set_control_number(("Instrument", "Measurement Setup", "Number Averages"), 64)

#Measure and save data 10 times
x = 0
y = 1
List = []
for _ in range(10):
    mx.set_annotation(("Annotations", "Measurement Status:"), "Currently taking measurement " + str(y))
    instrument.measure()
    y += 1
    x += 1
    FileName = (Directory + "Data\\" + suffix + "_" + str(x) + ".datx")
    mx.save_data(FileName)
    List += [FileName]
    if x != 10:
        time.sleep(5)
    

#Load and Average Data
mx.load_and_average_data(List, 100)

#Set Surface Processing to Only Have Data Fill On
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), True)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), False)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), False)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), False)

#Save the processed data allowing only data fill to be saved
Plot = ui.get_control(("Analysis", "Custom", "Data Center", "PVr"))
Plot.save_data(Folder + suffix + ".datx")

#Return Surface Processing to normal
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), False)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), True)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)

#Set Phase Averages for Alignment
mx.set_control_number(("Instrument", "Measurement Setup", "Number Averages"), 3)

#Update annotation for completed cavity
annotationPath = "Annotations", name
mx.set_annotation(annotationPath, "Measurement Complete.")

#conditional to set measurement status prompt after measurement is complete
measurementStatus = "Annotations", "Measurement Status:"
BC_R5_annotation = "Annotations", "BC R5:"

if BC_R5_annotation != "Measurement Complete.":
    mx.set_annotation(measurementStatus, f"Cavity {suffix} is complete, proceed to next measurement.")
else:
    mx.set_annotation(measurementStatus, f"Cavity {suffix} is complete, proceed to Final Analysis.")

#Notify of completion
ui.show_dialog("Measurement is complete.", ui.DialogMode.message_ok, message_font=Font)




