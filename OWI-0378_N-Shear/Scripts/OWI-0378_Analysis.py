"""
Mx user script

This script is to be used To process the data collected from OWI-0378 and produce final calibrated data for the TS under test as well as the RS used by default. This script uses 
the Nshearflats.exe, and PatchDataX.exe. It will finish populating the cal.txt file with all information from the collected data files. Then it will run the Nshearflats.exe to process
the data. Raw full aperture and processed clear aperture data will be saved for the TS under test. PatchDataX.exe will then be used to update the saved data files with the correct part
number and serial number.

Prerequisites:
    1. Data collected per OWI-0378
        -Must have following data files:
            1. R1
            2. R2
            3. R3
            4. R4
            5. R5
            6. R5s (Shear measurement)
    2. NShearFlats.exe and accompanying files in the folder, C:\\NShear\\.
    3. Patchdatax and accompanying files in the folder, C:\\PatchDataX\\.

-Will Martino 5/2/24

Patch Data was removed. Final data still had incorrect date. Instead R5 was loaded then subtracted to create null data. Then the final data for the TS was loaded, applying correct
PN, SN, and date to the final data.

-Will Martino 5/8/24
"""

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui, fiducials
from zygo import instrument, systemcommands
import subprocess
import re
import os
import shutil
from datetime import datetime

Font = ui.Font("tahoma", 24, ui.Font.FontStyle(3))

#Get cal.txt file and location of data files
#I messed with your stuff here will, it wasnt loading R5 but now it should (?) - Ethan 
build = mx.get_annotation(("Annotations", "Directory:"))
build = build.replace("\\\\", "\\")
Directory = "" + build
cal = Directory + "cal.txt"
Data = Directory + "Data\\"
#print(cal)
#print(Data)

#Load Data
PN = mx.get_attribute_string(("System", "Info", "Part Number"))
SN = mx.get_attribute_string(("System", "Info", "Part Serial Number"))
R5 = Data + "sn" + SN + "_R5.dat"
R5s = Data + "sn" + SN + "_R5s.dat"
print(f"R5:\n{R5}\n\n", f"R5s:\n{R5s}")
mx.load_data(R5)

#Complete the cal.txt file
## Get Center X, Center Y, and Domain Radius
Cx = mx.get_result_number(("Analysis", "Zernikes", "Circle Center X"), unit=Units.Pixels)
Cy = mx.get_result_number(("Analysis", "Zernikes", "Circle Center Y"), unit=Units.Pixels)
CameraSize = mx.get_attribute_number(("Instrument", "Measurement Setup", "Acquisition", "Camera Width"), unit=Units.Pixels)
Cy = CameraSize - Cy
Dr = mx.get_result_number(("Analysis", "Zernikes", "Circle Radius"), unit=Units.Pixels)

#function to extract tuples from f1 and f2 strings and turn them into lists -- witten by Ethan
def get_tuple_from_string(fiducial):
    #Use regular expression to extract the tuple
    tuple_pattern = r'\(([^)]+)\)' #\( and \) are literals -- 
    #([^)]+) is a capturing group [^)] means any character that is not a ")" and "+" means one or more occurances of such characters
    matches = re.search(tuple_pattern, fiducial)
    #Extract the tuple
    if matches:
        extracted_tuple = matches.group(1)
        output = extracted_tuple.split(',')
        output = [float(value.strip()) for value in output]
        print(output)
        return output
    else:
        print("ERROR: Tuple not found in the string")
        exit()

## Get Shear positions based on #1 fiducial
fs = fiducials.Fiducials()
mx.load_data(R5s)
sets = fs.get_num_sets() - 1 
for i in range(sets):           #This loop is in case extra working sets were created
    fs.delete_set(1)
f1 = str(fs.get_fiducial(1,0))
f1 = get_tuple_from_string(f1)
#print("f1: " + str(f1))
fxs = f1[0]
fys = f1[1]
#print(fxs)
#print(fys)
mx.load_data(R5)
sets = fs.get_num_sets() - 1
for i in range(sets):           #This loop is in case extra working sets were created
    fs.delete_set(1)
f2 = str(fs.get_fiducial(1,0))
f2 = get_tuple_from_string(f2)
fx = f2[0]
fy = f2[1]
Diffx = fxs - fx
Diffy = fys - fy

"""
print("f2: " + str(f2))
print("fxs: " + str(fxs))
print("fys: " + str(fys))
print("fx: " + str(fx))
print("fy: " + str(fy))
"""

## Update the cal.txt file
###Read cal.txt and store in variable "Info" in order to edit text
with open(cal, "r") as C:
    Info = C.read()

###Edit cal.txt file with values
Info = Info.replace("CenterX", str(Cx))
Info = Info.replace("CenterY", str(Cy))
Info = Info.replace("DR", str(Dr))
Info = Info.replace("ShearX", str(Diffx))
Info = Info.replace("ShearY", str(Diffy))
with open(cal, "w+") as C:
    C.write(Info)
C.close()

#Run NShearFlats.exe
try:
    subprocess.run([r"C:\\NShear\\NShearFlats.exe", cal])
except:
    subprocess.run([r"C:\NShear\Bin\x64\NShearFlats.exe", cal])
else:
    print("Failed to run NShearFlats.exe")
    ui.show_dialog("Failed to run NShearFlats.exe", ui.DialogMode.error_ok, title="Error")
    exit()

#archive RS data
rs_file = Directory + "Calc\\RF.dat"
archive_directory = r'\\ct-mid-fs09\optics\OPT_SHOP\QCcalibration\archive'
previous_cals_txt = archive_directory + "\\previous_cals.txt"
mx.load_data(rs_file)

#if cal txt does not exist, create it
if not os.path.exists(previous_cals_txt):
    f = open(previous_cals_txt, "w")
    f.close()

#get all previous cals from txt file and append to list
previous_cals = ["New"]
with open(previous_cals_txt, "r") as f:
    for line in f.readlines():
        if line != "\n":
            previous_cals.append(line)

#get mte id and update txt file if its new
MTE_ID = None
if len(previous_cals) != 1:
    MTE_ID = ui.show_dropdown_dialog("Please select reference MTE ID.", previous_cals, ui.DialogMode.message_ok_cancel, title="Select MTE ID", message_font=Font)
    #print(f"MTE ID selection: {MTE_ID}")

if len(previous_cals) == 1 or MTE_ID == 0:
    MTE_query = False
    while not MTE_query:
        MTE_ID = ui.show_input_dialog("Please input MTE ID of used reference.", "", ui.DialogMode.message_ok_cancel, title="Select MTE ID", message_font=Font)
        MTE_query = ui.show_dialog(f"Is this the correct MTE ID?:\n{MTE_ID}", ui.DialogMode.confirm_yes_no,  title="Select MTE ID", message_font=Font)

    with open(previous_cals_txt, "a") as f:
        f.write(MTE_ID + "\n")

if isinstance(MTE_ID, int):
    MTE_ID = previous_cals[MTE_ID]

MTE_ID = MTE_ID.strip("\n")
MTE_direc = archive_directory + f"\\{MTE_ID}"

#create directory for new mte id folder
try:
    os.makedirs(MTE_direc)
except Exception as e:
    print("directory exists")

#edit the sn of the rs file to contain the mte id
try:
    subprocess.run([r'C:\PatchDataX\patchdatax.exe', '-sn', MTE_ID, rs_file])
except:
    print("failed to run patchdata")

mte_file_string = f"{MTE_ID}_{datetime.now().strftime('%m-%d-%y_%H-%M-%S')}"
print(f"MTE File String: {mte_file_string}")

#copy rs file
print(f"MTE file string: {mte_file_string}")
shutil.copy2(rs_file, MTE_direc + f"\\{mte_file_string}.datx")

#Fix Part Number, Serial Number, and Date of TS Data file
File = Directory + "Calc\\TF.dat"
mx.load_data(R5)
mx.subtract_data(R5)
mx.add_data(File)
FA = Directory + "sn" + SN + "_FA.dat"
mx.save_data(FA)

#Load FA file
mx.load_data(FA)
#mx.rotate_data(180, Units.Degrees, False) #Metrology lab camera is physically rotated 180 degrees

#Set surface processing for CA file
##Ensure only Piston, Tilt and Power are removed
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

##Set remaining surface processing steps
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), True)
CA_get = "Annotations", "Clear Aperture Size"
CAstring = mx.get_annotation(CA_get)
CA = float(CAstring)
mx.set_control_number(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter"), CA, unit=Units.MilliMeters)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Filter Type"), "Convolution")
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Convolution Filter"), "Low Pass")
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Convolution Type"), "Average")
mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Convolution Size"), "3")
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Data Fill (1)", "Fill Type"), "Fill All Voids")
mx.set_control_string(("Analysis", "Surface Data Processing", "Data Fill (1)", "Fit Type"), "Cylinder")

#Save processed (CA) data
Plot = ui.get_control(("Analysis", "Custom", "Data Center", "PVr"))
Plot.save_data(Directory + "sn" + SN + "_CA.dat")

#Return surface processing to measurement sequence.
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), False)

#Send message notifying of completion
ui.show_dialog("Analysis is complete.", ui.DialogMode.message_ok, message_font=Font)
