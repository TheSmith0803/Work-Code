"""

this script will facilitate ball average setup time and reduce error by automating the input
of environmental and traceability factors

Written by Ethan Smith

"""



###### DO ERROR FILE CREATION SCRIPT FOR BALL AVERAGE AS WELL ######
######           POSSIBLY COMBINE WITH THIS SCRIPT?           ######

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, systemcommands
from datetime import date
import os
import tkinter
from tkinter import filedialog

Font1 = ui.Font("tahoma", 24, ui.Font.FontStyle(3))
Font2 = ui.Font("tahoma", 21, ui.Font.FontStyle(3))

PNselections = {
    0: "6024-0454-13",
    1: "6024-0430-15",
    2: "6024-0458-13",
    3: "6024-0455-13",
    4: "6024-0444-XX",
    5: "SER part",
}

PNend_0444_XX = {
    0: "-13",
    1: "-14",
    2: "-15" #40W f/0.75 is uncommon
}

#function to handle bad measurements
def tryMeasure():
    while True:
        try:
            instrument.measure()
            break
        except:
            measureError = ui.show_dialog("Failed to take measurement, all bad data. \nPress ok to try again.", ui.DialogMode.message_ok_cancel, message_font=Font1)
            if measureError == True: continue
            else: exit()

#functions more like a namespace than a class
class Test:

    def getTest():
        testType = ui.show_dropdown_dialog("Select the type of test...", ("Production", "Calibration"), ui.DialogMode.message_ok_cancel, message_font=Font1)
        return testType


    def calClause():
        print('Hello')
        #get the current year
        today_date = date.today()
        year = str(today_date)[0:4]
        #get/create year folder
        cal_directory = f"\\\\midfile01\\departments\\Optics\\Metro_Opt\\Zygo\\cals\\{year}\\"

        #get/create MTE ID folder
        MTE_id = ui.show_input_dialog("Please enter the MTE ID of the TS to be calibrated. (Please use all caps)", "", ui.DialogMode.message_ok_cancel, message_font=Font2)
        MTE_directory = cal_directory + f"{MTE_id}\\"
        mx.set_control_string(("System", "Info", "Part Serial Number"), MTE_id)
        mx.set_control_string(("Instrument", "Measurement Setup", "Info", "Part Number"), "")
        print(MTE_directory)

        #set directory annotation
        mx.set_annotation(("Annotations", "Directory"), MTE_directory)
        
        #create directory if it does not already exist
        if not os.path.exists(MTE_directory):
            os.makedirs(MTE_directory)
        else:
            pass
        
        #get FA/CA values #### MAKE A LIST OF ALL TOOLING PARTS THAT CAN BE BALL AVERAGED
        FA = ui.show_input_dialog("Input the FA in mm.", "", ui.DialogMode.message_ok_cancel, message_font=Font1)
        
        #set surface processing steps from measurement
        mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Edge Trim (1)"), True)
        mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), False)
        mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
        mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)
        mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), False)

        return FA, MTE_id, MTE_directory


    def prodClause():
        #get part #
        PNselection = ui.show_dropdown_dialog("Please select Part Number of TS under test.", list(PNselections.values()), ui.DialogMode.message_ok_cancel, message_font=Font1)
        PNtype = PNselections.get(PNselection)

        #Get FA and CA numbers and assign CA value to Clear Aperture Size annotation
        if PNtype == "6024-0454-13":
            FA = 61.55
            CA = 59.5
            CAstring = str(CA)
            mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
        elif PNtype == "6024-0430-15":
            FA = 81.45
            CA = 80.8
            CAstring = str(CA)
            mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
        elif PNtype == "6024-0458-13":
            FA = 101.2
            CA = 100
            CAstring = str(CA)
            mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
        elif PNtype == "6024-0455-13":
            FA = 114.4
            CA = 112.1
            CAstring = str(CA)
            mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
        elif PNtype == "6024-0444-XX":
            FA = 65.4
            CA = 64.2
            CAstring = str(CA)
            mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)
            
        #case for if there is a SER part. Asks user to manually input part #, as this is unavoidable
        elif PNtype == "SER part":
            SER_PN = ui.show_input_dialog("Please enter the part number for the SER TS.", "", ui.DialogMode.message_ok_cancel, message_font=Font1)
            PN = SER_PN
            FA = ui.show_input_dialog("Please enter the full aperture size for the SER TS.", "", ui.DialogMode.message_ok_cancel, message_font=Font1)
            CA = ui.show_input_dialog("Please enter the clear aperture size for the SER TS.", "", ui.DialogMode.message_ok_cancel, message_font=Font1)
            CAstring = str(CA)
            mx.set_annotation(("Annotations", "Clear Aperture Size"), CAstring)

        #4" f/0.75 only TS that has multiple endings -- this is for that case
        if PNtype == "6024-0444-XX":
            PNendselection = ui.show_dropdown_dialog("Please select the version of the TS under test.", list(PNend_0444_XX.values()), ui.DialogMode.message_ok_cancel, message_font=Font1)
            PNend = PNend_0444_XX.get(PNendselection)
            PN = PNtype[0:9] + PNend
        elif PNtype == "SER part":
            PN = PN
        else:
            PN = PNtype

        #Get serial number of part
        SN = ui.show_input_dialog("Please enter Serial Number of the TS.", "", ui.DialogMode.message_ok_cancel, message_font=Font1)

        #Set part information and set auto aperture
        mx.set_control_string(("Instrument", "Measurement Setup", "Info", "Part Number"), PN)
        mx.set_control_string(("System", "Info", "Part Serial Number"), SN)

        #sn folder string creation
        snFolderString = "sn" + str(SN)

        #some stuff to create a proper date for the dated folder
        today = date.today()
        today_string = str(today)
        date_list = today_string.rsplit("-")
        year, month, day = date_list[0], date_list[1], date_list[2]
        year_lastTwo = year[2:4]

        dateFolderString = month + "-" + day + "-" + year_lastTwo

        #function that compares two strings to one string to check how to create the working dir
        def metLabCheck(ident, str1, str2):
            #this conditional checks if you are on a certain system or not 
            if ident == str1 or ident == str2:
                WORKING_DIR = f"\\\\ct-mid-fs09\\Optics\\OPT_SHOP\\Zygo_Standard\\{PN}\\Assembly\\{snFolderString}\\{dateFolderString}\\"
                WORKING_DIR = str(fr"{WORKING_DIR}")
                #make sure directory doesnt exist, if it does, pass and return just the WORKING_DIR string
                if not os.path.exists(WORKING_DIR):
                    os.makedirs(WORKING_DIR)
                else:
                    pass

                return WORKING_DIR
            else:
                ui.show_dialog("Select where you wish to save your data.", ui.DialogMode.message_ok_cancel, message_font=Font1)
                root = tkinter.Tk()
                root.withdraw()
                root.attributes('-topmost', True)
                WORKING_DIR = filedialog.askdirectory(parent=root)

                WORKING_DIR = str(fr"{WORKING_DIR}")
                #make sure directory doesnt exist, if it does, pass and return just the WORKING_DIR string
                if not os.path.exists(WORKING_DIR):
                    os.makedirs(WORKING_DIR)
                else:
                    pass

                return WORKING_DIR

        #try to get system serial number, if it is not available, get the computer name instead. 
        #conditional to check names and numbers included
        try:
            systemSerialNum = instrument.get_system_serial_number()
            print(systemSerialNum)
            WORKING_DIR = metLabCheck(systemSerialNum, "652147", "652148")
        except MxError:
            print("Can't access System Serial Number, using computer name instead.")
            computerName = os.environ['COMPUTERNAME']
            WORKING_DIR = metLabCheck(computerName,  "CT-MID-ZOQC1000", "CT-MID-ZOQC02")

        #set the Directory annotation
        mx.set_annotation(("Annotations", "Directory"), WORKING_DIR)

        return FA, CA, SN, PN, CAstring

#SCRIPT EXECUTION 
#Get part number OR type of test (returns a boolean 0 or 1)
testType = Test.getTest()

print(testType)

if testType == 1:
    FA, MTE_id, MTE_directory = Test.calClause()
else:
    FA, CA, SN, PN, CAstring = Test.prodClause()

#get environmental conditions and apply them
temp = ui.show_input_dialog("Please enter the temperature of the room in celcius.", "", ui.DialogMode.message_ok_cancel, message_font=Font1)
humid = ui.show_input_dialog("Please enter the humidity of the room.", "", ui.DialogMode.message_ok_cancel, message_font=Font1)

mx.set_control_number(("Environmental", "Temperature"), float(temp), unit=Units.Celsius)
mx.set_control_number(("Environmental", "Relative Humidity"), float(humid), unit=Units.Percent)

#set measurement mode to PSI and averages to 3
mx.set_control_string(("Instrument", "Measurement Setup", "Measure Mode"), 'PSI')
mx.set_control_string(("Instrument", "Measurement Setup", "Number Averages"), '3')

#take measurement
tryMeasure()

#Set lateral resolution
Size = mx.get_result_number(("Analysis", "Surface", "Size X"), unit=Units.Pixels)
Resolution = FA / Size
instrument.set_cam_res(Resolution ,unit=Units.MilliMeters)

while True:
    if testType == True:
        mx.set_control_string(("Analysis", "Surface Data Processing", "Edge Trim (1)", "Edge Trim Size"), "3")
        break
    elif testType == False:
        #set auto aperture for measurements
        mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), True)
        mx.set_control_string(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Dimension"), "Fixed")
        mx.set_control_string(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter"), CAstring)
        break
    else:
        ui.show_dialog("Script is broken, proceed with manual measurement tracking and contact Ethan Smith. :(")
        continue

#take measurement to set lateral resolution
tryMeasure()

#put averages back to 10
mx.set_control_string(("Instrument", "Measurement Setup", "Number Averages"), '10')

#Ensure Piston, Tilt, and Power are removed (written by Nate A and Will M)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Fringe Order"), 'Twelfth')
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 0 0"), True)
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 1 1"), True)
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 1 -1"), True)
mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 2 0"), True)
mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Polynomial"), 'Zernike Fringe')
ZFROrder = ('0 0', '1 1', '1 -1', '2 0', '2 2', '2 -2', '3 1', '3 -1', '4 0', '3 3', '3 -3', '4 2', '4 -2', '5 1', '5 -1',
            '6 0', '4 4', '4 -4', '5 3', '5 -3', '6 2', '6 -2', '7 1', '7 -1', '8 0', '5 5', '5 -5', '6 4', '6 -4', '7 3', 
            '7 -3', '8 2', '8 -2', '9 1', '9 -1', '10 0', '12 0')
for order in enumerate(ZFROrder[4:]):
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove {}".format(order[1])), False)
mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Fringe Order"), 'Fourth')

#make sure the measurement number annotation is set to 1
mx.set_annotation(("Annotations", "Measurement Number"), "1")

ui.show_dialog("Proceed with measurements by pressing the start measurements button.", ui.DialogMode.message_ok, message_font=Font1)
