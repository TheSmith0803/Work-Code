#-*- coding: utf-8 -*-

#This script will take information from annotations 
#or text files, and use those parameters to 
#conduct the specified test

#Written by Ethan Smith

from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, motion, systemcommands
import time
import os
from partNumsAndInfo import tryMeasure, null_surface_processing
from PSD_Analysis import *
from MxIO import *


#set font for all windows
Font = ui.Font("tahoma", 20, ui.Font.FontStyle(3))

#get working directory
with open("lastwd.txt", "r") as wd:
    working_dir = wd.read()
    wd.close()

#create path to txt file
text_file = working_dir + "test.txt"

#link MxIO object, if object does not exist, alert the user to do the Setup
#the init for the test object is in the ATP-0011_Setup.py script
if os.path.exists(text_file):
    io = MxIO(text_file)
else:
    ui.show_dialog("MxIO object not found. Ensure setup is complete before pressing Start Test.", ui.DialogMode.warning_ok, title="MxIO object not found", message_font=Font)
    exit()

#io.print_all_data()

#import information
SN = mx.get_control_string(("System", "Info", "Part Serial Number"))
PN = mx.get_control_string(("Instrument", "Measurement Setup", "Info", "Part Number"))
CA = io.get("CA")
PVr = io.get("PVr")
PVr_Spec = io.get("PVr Spec")
rotation_amount = int(io.get("Rotation Amt"))
rotation_number = int(io.get("Rotation Num"))

#function to null all non setup related parameters
def null_parameters():
    mx.set_control_string(("System", "Info", "Part Serial Number"), '')
    mx.set_control_string(("Instrument", "Measurement Setup", "Info", "Part Number"), '')
    io.update("PVr", 0)
    io.update("CA", 0)
    io.update("FA", 0)
    io.update("PVr Spec", 0)
    io.update("Rotation Amt", 1)
    io.update("Rotation Num", 1)
    io.update("Working Directory", "NULL")
    
#setup and ensure global parameters are in place
#mx.set_control_string(("Instrument", "Measurement Setup", "Measure Mode"), 'PSI')

#Establish what kind of test it is by PVr spec value
# 10W, 20W, 40W
#identify wether a part is an ultrasphere or not
if PVr_Spec == "40W": ultrasphere = True
else: ultrasphere = False

########## IN ORDER TO CONDUCT TEST RUNS WITHOUT ##########
########## INSTRUMENT, COMMENT OUT tryMeasure()  ##########
##########      AND time.sleep(5) INSIDE OF      ########## 
##########         measurement_loop()            ##########
#func to take measurements and save data
def measurement_loop(iterations:int, phase_avg:int, fileName:str):
    #check if there was a measurement in progress...
    mip_query = False
    mip = int(io.get("Measurement in progress"))
    if mip:
        mip_query = ui.show_dialog(f"Would you like to start measurements where you left off? Measurement count is at {io.get("Measurement Num")}", ui.DialogMode.confirm_yes_no, title="Measurement sequence", message_font=Font)
        if not mip_query:
            ui.show_dialog(f'Measurement count is at {io.get("Measurement Num")}. (Measurement number can be adjusted with "Set Measurement Number" button)', ui.DialogMode.message_ok, title="Measurement sequence", message_font=Font)
            exit()

    if mip_query:
        mx.set_control_string(("Instrument", "Measurement Setup", "Number Averages"), str(phase_avg))
        #set the start of the count as the measurement that was interrupted
        i = int(io.get("Measurement Num"))
        for j in range(i, iterations + 1):
            print(f"Taking measurement {fileName}_{j}.datx")
            #tryMeasure()
            mx.save_data(working_dir + f"{fileName}_{j}.datx")
            i += 1
            io.update("Measurement Num", str(i))
            #time.sleep(5)
    else:
        io.update("Measurement in progress", str(1))
        mx.set_control_string(("Instrument", "Measurement Setup", "Number Averages"), str(phase_avg))
        i = 1
        for j in range(1, iterations + 1):
            print(f"Taking measurement {fileName}_{j}.datx")
            #tryMeasure()
            mx.save_data(working_dir + f"{fileName}_{j}.datx")
            i += 1
            io.update("Measurement Num", str(i))
            #time.sleep(5)

    io.update("Measurement in progress", str(0))


#rotation loop
def rotation_loop():
    rotation_amount = int(io.get("Rotation Amt"))
    rotation_number = int(io.get("Rotation Num"))

    if rotation_amount == 1:
        rot_list = [2, 3, 4, 5]
        user_rotations = ui.show_dropdown_dialog("How many rotations would you like to do?", rot_list, ui.DialogMode.message_ok, title="Rotations", message_font=Font)
        user_rotations = rot_list[user_rotations]
        io.update("Rotation Amt", str(user_rotations))
        rotation_amount = int(io.get("Rotation Amt"))
        
    #display prompt for doing next rotation 
    measure_start = ui.show_dialog(f"Press ok to proceed with R{rotation_number} measurements", ui.DialogMode.message_ok, title="Measurement sequence", message_font=Font)
    if measure_start:
        measurement_loop(10, 64, f"{SN}_R{rotation_number}")
        #reset measure count after loop completes
        io.update("Measurement Num", "1")
    else:
        ui.show_dialog("Press Start Test again when ready to proceed.", ui.DialogMode.message_ok, title="Measurement sequence", message_font=Font)
        exit()
        


#func for final processing of data
def process_and_save_data(rotations:bool=False, data_sets:int=1):
    rotation_amount = int(io.get("Rotation Amt"))
    rotation_number = int(io.get("Rotation Num"))

    #for future usage of the function
    if not rotations and data_sets > 1:
        raise ValueError("Multiple datasets not allowed without rotations.\nSet param 1 to True to do multiple data sets.")
    elif data_sets <= 0:
        raise ValueError(f"Parameter 2 must be greater than 0.\nYour input: {data_sets}")
    elif not isinstance(data_sets, int):
        raise ValueError(f"Parameter 2 must be a data type of int.\nYour input was {data_sets}, type was {type(data_sets)}")
    
    #set the rest of the surface processing steps
    #for when saving CA
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), True)
    mx.set_control_string(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Dimension"), "Fixed")
    mx.set_control_string(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter"), CA)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)

    if rotations:
        #TODO: change these loops to look at the rotation number 
        #and rotation amount instead...
        #get current rotation number...
        print(rotation_number)
        rot_set = []
        for i in range(1, 11):
            rot_set.append(working_dir + f"{SN}_R{rotation_number}_{i}.datx")
        
        mx.load_and_average_data(rot_set, 100.0)
        mx.save_data(working_dir + f"{SN}_R{rotation_number}.datx")
        
        if rotation_amount == rotation_number:
            #list for avgd files
            avg_files = []
            for i in range(1, data_sets + 1):
                avg_files.append(working_dir + f"{SN}_R{i}.datx")
            print(avg_files)
            #print(avg_files)
            #load and average all rotated files and save
            #TODO: figure out why this load and avereage dont work!
            #This one might be glitchy again for whatever reason...
            #mx.load_and_average_data(avg_files, 100, True)
            mx.load_data(avg_files[1])
            for i in range(2, len(avg_files)):
                mx.add_data(avg_files[i], use_fiducial_alignment=True)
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


#run test
def main_measurement_sequence():
    io.print_all_data()
    message = ui.show_dialog("Ready to proceed with measurements?\n(cavity is null and settled, fiducials are identified, system error subract is enabled...)", ui.DialogMode.message_ok_cancel, title="Measurement sequence", message_font=Font)
    #quit if user presses cancel
    if not message:
        ui.show_dialog("Press Start Test again when ready to proceed.", ui.DialogMode.message_ok, title="Measurement sequence", message_font=Font)
        exit()

    #check if user is measring an ultrasphere
    #if they are, ensure 2 rotations occur
    if ultrasphere:
        io.update("Rotation Query", str(1))
        rotation_loop()
        rotation_amount = int(io.get("Rotation Amt"))
        rotation_number = int(io.get("Rotation Num"))
        if int(rotation_amount) == int(rotation_number):
            process_and_save_data(True, int(rotation_amount))
        else:
            process_and_save_data(True)
            rotation_number = int(io.get("Rotation Num"))
            set_rotation = int(rotation_number) + 1
            io.update("Rotation Num", str(set_rotation))
            exit()
            

    #conditionals for all other aplanats
    elif not ultrasphere:
        if int(io.get("Rotation Query")) == 0:
            rot_query = ui.show_dialog("Would you like to do rotations on this part?", ui.DialogMode.confirm_yes_no, title="Rotation query", message_font=Font)
        
            if rot_query:
                io.update("Rotation Query", 1)
                rotation_loop()
                rotation_amount = int(io.get("Rotation Amt"))
                rotation_number = int(io.get("Rotation Num"))
                #TODO: process and save each rotation set individually, 
                #and once all rotations are completed, then process and save all rotations 
                process_and_save_data(True)
                rotation_number = int(io.get("Rotation Num"))
                set_rotation = int(rotation_number) + 1
                io.update("Rotation Num", str(set_rotation))
                exit()
            else:
                io.update("Rotation Query", 2)


        elif int(io.get("Rotation Query")) == 1:
            rotation_loop()
            rotation_amount = int(io.get("Rotation Amt"))
            rotation_number = int(io.get("Rotation Num"))
            if int(rotation_amount) == int(rotation_number):
                    process_and_save_data(True, int(rotation_amount))
            else: 
                process_and_save_data(True)
                rotation_number = int(io.get("Rotation Num"))
                set_rotation = int(rotation_number) + 1
                io.update("Rotation Num", str(set_rotation))
                exit()

        #conditional for single test
        if int(io.get("Rotation Query")) == 2:
            measurement_loop(10, 64, SN)
            process_and_save_data()
        
        ## The following code only executes once all measurements are taken ##

    mx.load_data(working_dir + f"{SN}_FA.datx")

    #navigate to and save reports
    ui.get_tab("Analysis").get_group("Custom").get_container("Metrology Report").show()
    ui.print(ui.PrintMode.Workspace, working_dir + f"sn{SN}_Figure.pdf")

    ui.get_tab("Analysis").get_group("Custom").get_container("PSD Analysis").show()

    try:
        #apply psd processing
        psd_analysis(float(io.get("NIF Multiplier")))
        ui.print(ui.PrintMode.Workspace, working_dir + f"sn{SN}_PSD.pdf")
    except Exception as e:
        #throw an error if psd processing is unable to be applied correctly
        ui.show_dialog("Error processing PSD. Please complete PSD report manually.\n"
                    "1. Reload FA data file\n"
                    f"2. Press {io.get("NIF Multiplier")} x NIF button\n"
                    "3. Save report in proper directory with print workspace button. "
                    "(File location will appear once user presses ok)\n"
                    f"Exception: {e, e.__traceback__}",
                    ui.DialogMode.error_ok, title="PSD Error")
        os.startfile(working_dir)

    psd_reset()

    #ask user if they would like to delete the inprocess measurements.
    delete_query = ui.show_dialog("Would you like to delete the in process measurement files? (final data will be saved)", ui.DialogMode.confirm_yes_no, message_font=Font)
    if delete_query:
        print("Deleting in process measurements...")
        if int(io.get("Rotation Query")) != 1:
            for i in range(1, 11):
                print(i)
                os.remove(working_dir + f"{SN}_{i}.datx")
        #remove rotation files
        else:
            rotation_amount = int(io.get("Rotation Amt"))
            for i in range(1, rotation_amount + 1):
                for j in range(1, 11):
                    os.remove(working_dir + f"{SN}_R{i}_{j}.datx")
        print("All data deleted")

#running section of the script                   
#take measurements
main_measurement_sequence()

#set averages back to 3 and destroy test object
mx.set_control_string(("Instrument", "Measurement Setup", "Number Averages"), '3')
io.destroy()

#notify user of completion and open the location of the data
ui.show_dialog("Test complete.", ui.DialogMode.message_ok, message_font=Font)
os.startfile(working_dir)
