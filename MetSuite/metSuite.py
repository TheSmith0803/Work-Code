"""
The purpose of this module is to facilitate metrology scripting
using the scripting modules included in mx
"""


#import zygo modules
from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, systemcommands
import time
from tkinter import filedialog
import os
from datetime import date

#default font for messages
Font = ui.Font("tahoma", 24, ui.Font.FontStyle(3))

#TODO: Make enough functions to justify grouping functions, then possibly 
#encapsulate related functions into classes.  

#METHODS
#UTILITIES (splitting methods into different files eventually)
#handles bad measurements
def try_measure(message="Failed to take measurement.\nPress ok to try again.",font=Font):
    while True:
        try:
            instrument.measure()
            break
        except:
            measureError = ui.show_dialog(message, ui.DialogMode.message_ok_cancel, font)
            if measureError: continue
            else: exit()


#to handle single measurement sequences
#param 1 is how many measurements to take and save 
#param 2 is how many phase averages for each measurement
#param 3 is the path the data will be saved to 
#param 4 is filename, with a default value of MyData
def measurement_loop(iterations:int, phase_avg:int, path:str, fileName:str="MyData", interval:int=5):
    mx.set_control_string(("Instrument", "Measurement Setup", "Number Averages"), str(phase_avg))

    path_end = path.endswith("\\")
    if not path_end:
        path = path + "\\"

    for i in range(1, iterations + 1):
        try_measure()
        mx.save_data(path + f"{fileName}_{i}.datx") 
        time.sleep(interval)



#rotations parameter defines wether or not multiple data sets are going to be loaded and averaged
#second parameter is wether or not to use fid_alignment for loading and averaging
#third arg will be data sets, defining how many data sets to average  
def process_and_save_data(CA:float, rotations:bool=False, fid_align:bool=False, data_sets:int=1):

    if not rotations and data_sets > 1:
        raise ValueError("Multiple datasets not allowed without rotations.\nSet param 1 to True to process multiple data sets.")
    elif data_sets <= 0 or type(data_sets) != type(1):
        raise ValueError("Parameter 2 must be a positive integer.")
    #set the rest of the surface processing steps
    #for when saving CA
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), True)
    mx.set_control_string(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Dimension"), "Fixed")
    mx.set_control_string(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter"), CA)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)

    if rotations:
        #load and average all data sets
        for i in range(1, data_sets + 1):
            #list is in loop so data can be avgd per each iteration
            test_files = []
            for j in  range(1, 11):
                test_files.append(working_dir + f"{SN}_R{i}_{j}.datx")
            
            mx.load_and_average_data(test_files, 100.0)
            mx.save_data(working_dir + f"{SN}_R{i}.datx")
            test_files.clear()
            #print(f"{SN}_R{i}.datx")
        
        #list for avgd files
        avg_files = []
        for i in range(1, data_sets + 1):
            avg_files.append(working_dir + f"{SN}_R{i}.datx")
        
        #print(avg_files)
        #load and average all rotated files and save
        if fid_align:
            mx.load_and_average_data(avg_files, 100, True)
        else:
            mx.load_and_average_data(avg_files, 100)
        mx.save_data(working_dir + f"{SN}_FA.datx")
        ui.get_control(("Measurement", "Measurement", "Surface", "Surface Data")).save_data(working_dir + f"{SN}_CA.datx")
        
        avg_files.clear()
    
    #process data when there are no rotations
    if not rotations:
        test_files = []
        for i in  range(1, 11):
            test_files.append(working_dir + f"{SN}_{i}.datx")

        
        mx.load_and_average_data(test_files, 100.0)
        mx.save_data(working_dir + f"{SN}_FA.datx")
        ui.get_control(("Measurement", "Measurement", "Surface", "Surface Data")).save_data(working_dir + f"{SN}_CA.datx")



#rotation loop
#Take in a parameter for how many iterations, phase averages, and rotations
def rotation_loop():
    for i in range(1, 3):
        measure_start = ui.show_dialog(f"Press ok to proceed with R{i} measurements", ui.DialogMode.message_ok, title="Measurement sequence", message_font=Font)
        if measure_start:
            measurement_loop(10, 64, f"{SN}_R{i}")
        else:
            ui.show_dialog("Press Start Test again when ready to proceed.", ui.DialogMode.message_ok, title="Measurement sequence", message_font=Font)
            exit()

    #ask user if third rotation is necessary
    third_rot_query = ui.show_dialog("Would you like to do a third rotation?", ui.DialogMode.confirm_yes_no, title="Measurement sequence", message_font=Font)
    if third_rot_query:
        test_num = 3
        measurement_loop(10, 64, f"{SN}_R3")
    else:
        test_num = 2
    
    return test_num


def set_sphere_zernikies():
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


def setPartInfo():
    mx.set_

def setEnvironment():
    print("null")

def getDirectory():
    print("null")
