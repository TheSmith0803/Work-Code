"""
Mx user script

This script is to be used to take measurments when performing an N-Shear test per OWI-0378. It will create the folder for data storage, take the measurement,
save all the data files, load and average the data files then save the final data file for the measurment. It has standardized file names that will be used
for the final data analysis.

Prerequisites:
    1. Fiducials must be picked out
    2. Measurement setup must be performed
        -Part information input
        -Environment conditions input
        -Lateral calibration

-Will Martino 4/2/24
"""

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, systemcommands

#Show the Data Center
ui.get_tab("Analysis").get_group("Custom").get_container("Data Center").show()

#Dropdown menu to select the cavity being measured
selections = {
    0: "R1, 0 degrees",
    1: "R2, 72 degrees",
    2: "R3, 144 degrees",
    3: "R4, 216 degrees",
    4: "R5, 288 degrees",
    5: "Shear",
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
    suffix = "R1"
    name = "R1:"
elif Cavity == 1:
    suffix = "R2"
    name = "R2:"
elif Cavity == 2:
    suffix = "R3"
    name = "R3:"
elif Cavity == 3:
    suffix = "R4"
    name = "R4:"
elif Cavity == 4:
    suffix = "R5"
    name = "R5:"
elif Cavity == 5:
    suffix = "R5s"
    name = "Shear:"

#Create folder for data storage
Directory = mx.get_annotation(("Annotations", "Directory:"))
Folder = Directory + "\\Data\\"
if not os.path.exists(Folder):
    os.makedirs(Folder, exist_ok=True)
    open_network = Folder

#Ensure only Piston, Tilt and Power are removed
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Fringe Order"), 'Twelfth')
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 0 0"), True)
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 1 1"), True)
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 1 -1"), True)
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 2 0"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Polynomial"), 'Zernike Fringe')
ZFROrder = ('0 0', '1 1', '1 -1', '2 0', '2 2', '2 -2', '3 1', '3 -1', '4 0', '3 3', '3 -3', '4 2', '4 -2', '5 1', '5 -1', '6 0', '4 4', '4 -4', '5 3', '5 -3', '6 2', '6 -2', '7 1', '7 -1', '8 0', '5 5', '5 -5', '6 4', '6 -4', '7 3', '7 -3', '8 2', '8 -2', '9 1', '9 -1', '10 0', '12 0')
for order in enumerate(ZFROrder[4:]):
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove {}".format(order[1])), False)
mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Fringe Order"), 'Fourth')

#Set remaining surface processing steps
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), False)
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
SN = mx.get_control_string(("System", "Info", "Part Serial Number"))
x = 0
y = 1
List = []
for _ in range(10):
    mx.set_annotation(("Annotations", "Measurement Status:"), "Currently taking measurement " + str(y))
    instrument.measure()
    x += 1
    FileName = (Folder + "sn" + SN + "_" + suffix + "_" + str(x) + ".dat")
    mx.save_data(FileName)
    List += [FileName]
    y += 1

#Load and Average Data
mx.load_and_average_data(List, 100)

#Set Surface Processing to Only Have Data Fill On
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), True)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), False)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), False)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), False)

#Save the processed data allowing only data fill to be saved
Plot = ui.get_control(("Analysis", "Custom", "Data Center", "Pvr"))
Plot.save_data(Folder + "sn" + SN + "_" + suffix + ".dat")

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

#Read cal.txt and store in variable "Info" in order to edit text
cal = Directory + "cal.txt"
with open(cal, "r") as C:
    Info = C.read()

#This is now taken care of in the setup script
#Edit cal.txt file with filename of measured cavity.
#Info = Info.replace(suffix + "_FileName", "sn" + SN + "_" + suffix)
#with open(cal, "w+") as C:
#    C.write(Info)

C.close()

#Notify of completion
if Annotate[:-1] == "Shear":
    ui.show_dialog("Measurement is complete.", ui.DialogMode.message_ok, message_font=Font)
    mx.set_annotation(("Annotations", "Measurement Status:"), Annotate[:-1] + " is complete. Proceed to Final Analysis.")
else:
    ui.show_dialog("Measurement is complete.", ui.DialogMode.message_ok, message_font=Font)
    mx.set_annotation(("Annotations", "Measurement Status:"), Annotate[:-1] + " is complete. Setup next cavity.")

