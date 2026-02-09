"""
This script is to be used in to create calbirated error file to be used for Smart Accessories.
Once completed the created error file can be loaded on to the accessory.
Prerequisites:
    1. Completed calibration for assembly under test per IWI-0189.
    2. Load the _FA.datx file from the calibration. Full aperture and unprocessed data.
    3. Pick out SACC fiducials.

-Will Martino 6/25/24

*********UPDATE*********

Script now makes heavier use of settings files
Process for data processing will be laid out below

--------

-Ethan Smith 4/9/25
"""


import os
import sys
import shutil as sh
sys.path.insert(1, "C:\\ProgramData\\Zygo\\Mx\\Scripting")
from zygo import core
from zygo import mx, ui
from zygo import instrument, motion
from zygo.units import Units
from zygo import connectionmanager as cm

#function to restore init state
def restore_init(settings):
    mx.load_settings(settings)
    os.remove(settings)


#enable external running of script
if not cm._connected:
    cm.connect()
    print("Connecting to Mx...")
elif cm._connected:
    print("Connected to Mx...")
else:
    print("Unable to find instance of Mx, exiting script.")
    exit()

#Check that Prerequisites have been met
Font = ui.Font("tahoma", 18, ui.Font.FontStyle(3))
Setup = ui.show_dialog("Is the _FA.datx file loaded and are the fiducials picked out?", ui.DialogMode.confirm_yes_no, message_font=Font)
if Setup:
    pass
else:
    ui.show_dialog("Sorry, you must load the _FA.datx file and pick out the fiducials to proceed.", ui.DialogMode.message_ok, message_font=Font)
    exit()

#Get the folder of the loaded data file
FileName = mx.get_attribute_string(("System", "System", "Load", "Data Filename"))
FullPath = mx.get_attribute_string(("System", "System", "Load", "Data File Full Path"))
Delete = len(FileName)
Directory = FullPath[:-Delete]
SN = mx.get_attribute_string(("System", "Info", "Part Serial Number"))
PN = mx.get_attribute_string(("System", "Info", "Part Number"))
ShortPN = PN[:-3]
#get inital app state and store it in a varaible
#SettingsFile = mx.get_attribute_string(("System", "Settings Filename"))

#Establish if assembly under test is a sphere or flat and what its CA is.
if ShortPN == "6024-0454":
    CA = 59.5
    Type = "Sphere"
elif ShortPN == "6024-0444":
    CA = 64.3
    Type = "Sphere"
elif ShortPN == "6024-0430":
    CA = 80.8
    Type = "Sphere"
elif ShortPN == "6024-0399":
    CA = 90.3
    Type = "Sphere"
elif ShortPN == "6024-0404":
    CA = 96.0
    Type = "Sphere"
elif ShortPN == "6024-0410":
    CA = 97.1
    Type = "Sphere"
elif ShortPN == "6024-0458":
    CA = 100
    Type = "Sphere"
elif ShortPN == "6024-0455":
    CA = 112.1
    Type = "Sphere"
elif ShortPN == "6024-0414":
    CA = 131.8
    Type = "Sphere"
elif ShortPN == "6024-0413":
    CA = 135.9
    Type = "Sphere"
elif ShortPN == "6024-0417":
    CA = 143.8
    Type = "Sphere"
elif ShortPN == "6024-0405":
    CA = 145.1
    Type = "Sphere"
elif ShortPN == "6024-0488":
    CA = 150
    Type = "Flat"
elif ShortPN == "6024-0485":
    CA = 100
    Type = "Flat"


#Save current state of application to be reloaded at the end of the script
init_state = r"\\ct-mid-fs09\Optics\OPT_SHOP\Zygo_Standard\IWI-0189\Scripting\init_state.setx"
if not os.path.exists(init_state):
    mx.save_settings(init_state)
else:
    mx.load_settings(init_state)

#Load HP FFT setting file 
#mx.load_settings(r"C:\Repos\IWI-0189_SACC_Error_File\settings_files\HPFFTv3_nsa.setx")
mx.load_settings(r"\\ct-mid-fs09\optics\opt_shop\zygo_standard\IWI-0189\Scripting\new_process\settings_files\HPFFTv3_nsa.setx")
#ensure power is active on spherical parts
if Type == "Sphere":
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 2 0"), True)

#Navigate to PVr for saving of data
ui.get_tab("Analysis").get_group("Surface").get_container("PVr").show()

#FFT filtering -- long period for high pass filtering || short period for low pass
long_period = CA / 40
short_period_hp = instrument.get_cam_res(unit=Units.MilliMeters) * 10
print(f"long period: {long_period}\nshort period HP: {short_period_hp}")
mx.set_control_number(("Analysis", "Surface Data Processing", "Filter (1)", "FFT Long Period"), long_period)

mx.set_control_number(("Analysis", "Surface Data Processing", "Filter (2)", "FFT Short Period"), short_period_hp)
#Save HP FFT processed data
mx.analyze()
plot = "Analysis", "Surface", "PVr", "PVr Tool Panel", "Input"
ui.get_control(plot).save_data(Directory + "sn" + SN + "_HPFFT.datx")

#Load LP FFT settings file
#mx.load_settings(r"C:\Repos\IWI-0189_SACC_Error_File\settings_files\LPFFTv3_nsa.setx")
mx.load_settings(r"\\ct-mid-fs09\optics\opt_shop\zygo_standard\IWI-0189\Scripting\new_process\settings_files\LPFFTv3_nsa.setx")
#ensure power is active on spherical parts
if Type == "Sphere":
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 2 0"), True)

#Get short period value by means of CA/40 = short period
short_period_lp = CA / 40
print(f"short period LP: {short_period_lp}")
mx.set_control_number(("Analysis", "Surface Data Processing", "Filter (1)", "FFT Short Period"), short_period_lp)
#apply saved HP FFT file to add sequence step
mx.set_control_string(("Analysis", "Surface Data Processing", "Add (1)", "Add File"), Directory + "sn" + SN + "_HPFFT.datx")
#change auto aperture based upon CA
mx.set_control_number(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter"), CA)

#Save final processed data
mx.analyze()
ui.get_tab("Measurement").show()
plot = "Measurement", "Measurement", "Surface", "Surface Data"
ui.get_control(plot).save_data(Directory + "sn" + SN + "_SACC_Error.datx")

#store CA data file path and SACC Error data file path in variable
ca_path = Directory + "sn" + SN + "_CA.datx"
sacc_err_path = Directory + "sn" + SN + "_SACC_Error.datx"


#######################################################################################
#Implement a saving of the data with subsampling applied for the MDS specifically!!!
#mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Subsample (1)"), True)
#######################################################################################

#Create snxxxxxx_Data folder and snxxxxxx_Data_MDS folder
if not os.path.exists(Directory + "sn" + SN + "_Data"):
    os.makedirs(Directory + "sn" + SN + "_Data")

if not os.path.exists(Directory + "sn" + SN + "_Data_MDS"):
    os.makedirs(Directory + "sn" + SN + "_Data_MDS")
    
usb_data_loc = Directory + "sn" + SN + "_Data\\"
mds_data_loc = Directory + "sn" + SN + "_Data_MDS\\"

#Copy CA and SACC_Error files over to the newly created snxxxxxx_Data folder
try:
    sh.copy(ca_path, usb_data_loc)
    sh.copy(ca_path, mds_data_loc)
except FileNotFoundError:
    ui.show_dialog("Cannot find CA file. Please save CA file in the following format.\n snXXXXXX_CA.datx", ui.DialogMode.error_ok)
    restore_init(init_state)
    exit()
except Exception as e:
    ui.show_dialog(f"Unhandled exception:\n {e}", ui.DialogMode.error_ok)
    restore_init(init_state)
    exit()

try:    
    sh.copy(sacc_err_path, usb_data_loc)
    sh.copy(sacc_err_path, mds_data_loc)
except FileNotFoundError:
    ui.show_dialog("Cannot find SACC error file. Please save contact engineering.", ui.DialogMode.error_ok)
    restore_init(init_state)
    exit()
except Exception as e:
    ui.show_dialog(f"Unhandled exception:\n {e}", ui.DialogMode.error_ok)
    restore_init(init_state)
    exit()

#Load CA and SACC_Error individually and save them with subsampling applied in 
#snxxxxxx_Data_MDS folder
usb_ca = usb_data_loc + "sn" + SN + "_CA.datx"
usb_err = usb_data_loc + "sn" + SN + "_SACC_Error.datx"
mds_ca = mds_data_loc + "sn" + SN + "_CA.datx"
mds_err = mds_data_loc + "sn" + SN + "_SACC_Error.datx"

mx.load_settings(r"\\ct-mid-fs09\optics\opt_shop\zygo_standard\IWI-0189\Scripting\new_process\settings_files\subsampling.setx")
mx.load_data(mds_ca)
ui.get_control(plot).save_data(mds_ca)
mx.load_data(mds_err)
ui.get_control(plot).save_data(mds_err)

#Copy "using optical accessories" pdf to both folders
omp0559c = r"\\ct-mid-fs09\optics\OPT_SHOP\Zygo_Standard\Using_Calibration_Files_With_Optical_Elements_OMP-0559C.pdf"
sh.copy(omp0559c, usb_data_loc)
sh.copy(omp0559c, mds_data_loc)

#Rename the saved error files
try:
    os.rename(usb_err, usb_data_loc + "sn" + SN + "_Error.datx")
except FileExistsError:
    pass
try:
    os.rename(mds_err, mds_data_loc + "sn" + SN + "_Error.datx")
except FileExistsError:
    pass

#Notify user of completion
Setup = ui.show_dialog("Error file has been created, would you like to open the form manufacturing application?", ui.DialogMode.confirm_yes_no, message_font=Font)
if Setup:
    mx.open_application(r"C:\Program Files\Zygo\Mx\UserSetup\Apps\FormManufacturing.appx")
else:
    ui.show_dialog("Thank you, please come back soon!", ui.DialogMode.message_ok, message_font=Font)


#reload initial state of app and delete settings file
mx.load_settings(init_state)
os.remove(init_state)

os.startfile(usb_data_loc)
os.startfile(mds_data_loc)
