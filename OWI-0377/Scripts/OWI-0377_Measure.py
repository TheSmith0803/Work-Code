#written by Ethan Smith
#this script is used to run the measurement sequence for the ball average test.

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, systemcommands
import os
import tkinter as tk
from tkinter import filedialog

Font = ui.Font("tahoma", 24, ui.Font.FontStyle(3))

#function to handle bad measurements
def tryMeasure():
    while True:
        try:
            instrument.measure()
            break
        except:
            measureError = ui.show_dialog("Failed to take measurement, all bad data. \nPress ok to try again.", ui.DialogMode.message_ok_cancel, message_font=Font)
            if measureError == True: continue
            else: exit()

#make sure there is data present in mx
mx.set_control_string(("Instrument", "Measurement Setup", "Number Averages"), "3")
tryMeasure()

#get the working directory and serial number
WORKING_DIR = mx.get_annotation(("Annotations", "Directory"))
SN = mx.get_attribute_string(("System", "Info", "Part Serial Number"))

#set the measurement mode to PSI and set phase averages to 10
mx.set_control_string(("Instrument", "Measurement Setup", "Measure Mode"), 'PSI')
mx.set_control_string(("Instrument", "Measurement Setup", "Number Averages"), '10')

#function to handle the measurement process (should remember what measurement you are on)
def measure_Sequence():

    measurement_num = int(mx.get_annotation(("Annotations", "Measurement Number")))
    
    while measurement_num <= 25:
        measurement_inProcess = ui.show_dialog(f"Press Ok to proceed with measurement {str(measurement_num)}.", ui.DialogMode.message_ok_cancel, message_font=Font)
        
        if measurement_inProcess == True:
            mx.set_control_string(("Instrument", "Measurement Setup", "Number Averages"), "10")
            #DISABLE FOR DEMO
            tryMeasure()
            measure_Confirm = ui.show_dialog(f"Review data. Press cancel to retake measurement.", ui.DialogMode.message_ok_cancel, message_font=Font)
            if measure_Confirm == True:
                #print(WORKING_DIR)
                #DISABLE FOR DEMO
                mx.save_data(WORKING_DIR + f"\\sn{SN}_{measurement_num}.datx")
                measurement_num += 1
                mx.set_annotation(("Annotations", "Measurement Number"), measurement_num)
            else:
                print(measurement_num)
                continue
        else: 
            exit()
    
    
measure_startQuery = ui.show_dialog("Are you ready to proceed with measurements?", ui.DialogMode.message_ok_cancel, message_font=Font)

if measure_startQuery == True:
    measure_Sequence()
else:
    exit()

#create empty list to store directory locations of data files
#and identify them
direcFileList = []
fileNames = []
notDoneMeasure = []
for i in range(1, 26):
    #for checking if each file exists
    fileNames.append(f"sn{SN}_{i}.datx")
    #for saving data
    direcFileList.append(WORKING_DIR + f"sn{SN}_{i}.datx")
for file in fileNames:
    if os.path.exists(WORKING_DIR + file):
        continue
    else:
        notDoneMeasure.append(file)

if notDoneMeasure:
    warning = ui.show_dialog("There are missing measurements! Please check that you did not skip any!",
                              ui.DialogMode.message_ok, message_font=Font)
    #try to fix this i guess (maybe)
    r = tk.Tk()
    r.withdraw()  
    r.clipboard_clear()
    r.clipboard_append(str(WORKING_DIR))
    r.update() 
    r.destroy()
    os.startfile(WORKING_DIR)
    exit()
else:
    print(notDoneMeasure)
    print(tuple(direcFileList))
    mx.load_and_average_data(tuple(direcFileList), 100, False)
    mx.save_data(WORKING_DIR + f"sn{SN}_FA.datx")
    processed_data = "Measurement", "Measurement", "Surface", "Surface Data"
    savePD = ui.get_control(processed_data).save_data(WORKING_DIR + f"sn{SN}_CA.datx")

delete_query = ui.show_dialog("Would you like to delete the in process measurement files? (final data will still be saved)", ui.DialogMode.confirm_yes_no, message_font=Font)

if delete_query == True:
    #delete all measurement files
    for file in range(1, 26):
        os.remove(WORKING_DIR + f"sn{SN}_{file}.datx")
else:
    pass

finish_test = ui.show_dialog("Test completed.", ui.DialogMode.message_ok, message_font=Font)
mx.set_annotation(("Annotations", "Measurement Number"), "1")

os.startfile(WORKING_DIR)
