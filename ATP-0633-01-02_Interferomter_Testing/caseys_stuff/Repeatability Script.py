#-*- coding: utf-8 -*-
#Sequentialized Repeatability Script
#Copyright Antonio Tran 2023
#Version 1.0.0

from zygo import core
from zygo import mx, ui, mst
from zygo import instrument, motion
import zygo.dynaphase
from zygo.units import Units
from zygo import slices
from zygo import masks
#from zygo import Units
import zygo.core as c
import zygo.systemcommands as sc
import zygo

from zygo import connectionmanager as cm
import statistics

import math

import os
import tkinter as tk
from tkinter import ttk
from datetime import date
import glob
import shutil

import time
import csv

# getting a function to send emails
import smtplib

cm.connect()

window = tk.Tk()
window.title("Repeatability Tool")
window.geometry('290x180')


label_instr_type = ttk.Label(window, text="Select Instrument Type:")
label_instr_type.grid(column=0, row=2)

label_meas_type = ttk.Label(window, text="Select Measurement Type(s):")
label_meas_type.grid(column=0, row=3)

label_cavity_length = ttk.Label(window, text="Cavity Length (mm):")
label_cavity_length.grid(column=0, row=4)

def update_cavity_length(*args):
    selected_instrument = instrument_type.get()
    if "MST" in selected_instrument:
        cavity_length_entered.config(state=tk.NORMAL)
    else:
        cavity_length_entered.config(state=tk.DISABLED)

cavity_length = tk.StringVar()
cavity_length_entered = ttk.Entry(window, width=12, textvariable=cavity_length)
cavity_length_entered.grid(column=1, row=4)
cavity_length_entered.config(state=tk.DISABLED)


def update_measurement_type(*args):
    """
    Update the measurement types in the measurement_listbox based on the selected instrument type.

    Args:
        *args: Variable number of arguments.

    Returns:
        None
    """
    selected_instrument = instrument_type.get()
    if "MST" in selected_instrument:
        measurement_listbox.delete(0, tk.END)
        for measurement in measurement_types_MST:
            measurement_listbox.insert(tk.END, measurement)
    else:
        measurement_listbox.delete(0, tk.END)
        for measurement in measurement_types:
            measurement_listbox.insert(tk.END, measurement)

instrument_types = ["USB3", "1.2k", "2.4k", "3.3k", "1.2+", "HD", "HDX", "DynaFiz", "HD MST", "HDX MST", "MST+"]
instrument_type = tk.StringVar()
instrument_dropdown = ttk.Combobox(window, width=12, textvariable=instrument_type)
instrument_dropdown['values'] = instrument_types
instrument_dropdown.grid(column=1, row=2)

instrument_dropdown.bind("<<ComboboxSelected>>", update_cavity_length)

measurement_types = ["PSI", "PSI_RING", "QPSI", "QPSI_RING", "DynaPhase"]
measurement_types_MST = ["DynaPhase", "FTPSI", "FTPSI_RING", "WS-QPSI", "WS-QPSI_RING"]

measurement_listbox = tk.Listbox(window, selectmode=tk.MULTIPLE, width=15, height=5)
measurement_listbox.grid(column=1, row=3)

measurement_dropdown = ttk.Combobox(window, width=12)  # Optional: Remove textvariable
#measurement_dropdown.grid(column=2, row=3)

measurement_dropdown.bind("<<ComboboxSelected>>", update_measurement_type)
instrument_type.trace_add('write', lambda *args: update_measurement_type())

measurement_types_array = []

def get_measurement_types():
    """
    Get the selected measurement types from the measurement_listbox.

    Returns:
        list: A list of selected measurement types.
    """
    measurement_types_array.clear()
    for measurement in measurement_listbox.curselection():
        measurement_types_array.append(measurement_listbox.get(measurement))
    return measurement_types_array


def calculate_mean(data):
    return sum(data) / len(data)

def calculate_variance(data, mean):
    return sum((x - mean) ** 2 for x in data) / len(data)

def calculate_std(data):
    mean = calculate_mean(data)
    variance = calculate_variance(data, mean)
    std = variance ** 0.5
    return std

def create_old(directory, name):
    """
    Create a unique subdirectory in the given directory.

    Args:
        directory (str): The directory path where the subdirectory will be created.
        test_type (str): The type of test being performed.

    Returns:
        str: The path of the created subdirectory.
    """

    i = 1

    while True:
        folder_name = f"{name}_{i}"
        network = os.path.join(directory, folder_name)

        if not os.path.exists(network):
            os.makedirs(network, exist_ok=True)
            print("Created: " + network)
            return network

        i += 1


def keep_newest(directory, x):
    """
    Keep the newest x files from the given directory to a subdirectory representing the trial number.

    Args:
        directory (str): The directory path where the files are located.
        x (int): The number of files to keep
        test_type (str): The type of test being performed.

    Returns:
        None
    """
    files = glob.glob(os.path.join(directory, "*.datx"))
    files.sort(key=os.path.getmtime)

    # Loop to move excess files to "Old" subdirectory
    for file_to_delete in files[:-x]:
        newpath = os.path.join(directory, "Old")
        if not os.path.exists(newpath):
            os.makedirs(newpath)
        os.rename(file_to_delete, os.path.join(newpath, os.path.basename(file_to_delete)))
        print("Moved: " + file_to_delete)


def wsqpsi_length() -> float:
    """
    Adjusts the length of the cavity based on WS-QPSI measurement.

    Returns:
        float: The adjusted length of the cavity in millimeters.
    """
    type = ("Instrument", "Measurement Setup", "Measure Mode")
    mx.set_control_string(type, "WS-QPSI")

    msg = ui.show_input_dialog("What is the estimated length of the cavity in mm?", "0", ui.DialogMode.message_ok)
    cavity_length_path = ("Instrument", "Measurement Setup", "Ftpsi", "Cavity Length")
    mx.set_control_number(cavity_length_path, float(msg), unit=Units.MilliMeters)

    adjust = ("Instrument", "Measurement Setup", "Adjust Cavity Length")
    mx.set_control_bool(adjust, True)

    num_avs = ("Instrument", "Measurement Setup", "Number Averages")
    mx.set_control_number(num_avs, 1, Units.NoUnits)

    instrument.measure()

    new_adjust = mx.get_control_number(cavity_length_path, unit=Units.MilliMeters)

    mx.set_control_bool(adjust, False)

    return new_adjust



def set_settings(measurement_type, instr_type):
    """
    Set the measurement settings in Mx based on the measurement type and instrument type.

    Args:
        measurement_type (str): The type of measurement (e.g., PSI, QPSI, DynaPhase).
        instr_type (str): The type of instrument (e.g., USB3, 1.2k, 2.4k, 1.2+, 3.3k).

    Returns:
        None
    """

    measure_mode = ("Instrument", "Measurement Setup", "Measure Mode")
    camera_mode = ("Instrument", "Measurement Setup", "Camera Mode")
    source_mode = ("Instrument", "Measurement Setup", "Source Mode")
    num_averages = ("Instrument", "Measurement Setup", "Number Averages")
    modulation = ("Instrument", "Measurement Setup", "Modulation Threshold")
    shutter_speed = ("Instrument", "Measurement Setup", "Shutter Speed")
    num_measures = 0

    twosigrmspath = ("Instrument", "Wavefront Test", "2σ RMS Simple Repeatability")
    meanrmspath = ("Instrument", "Wavefront Test", "Mean RMS Wavefront Repeatability")
    twosigmwavefront = ("Instrument", "Wavefront Test", "2σ RMS Wavefront Repeatability")
    ninetyninepointfive = ("Instrument", "Wavefront Test", "99.5% Peak Pixel Deviation")

    def set_common_controls(measurement_type, instr_type):
        
        if measurement_type != "DynaPhase":
            if instr_type in ["USB3", "3.3k", "HDX", "HDX MST", "2.4k", "HD", "HD MST", "MST+"]:
                mx.set_control_number(twosigrmspath, 0.06, Units.NanoMeters)
                mx.set_control_number(meanrmspath, 0.2, Units.NanoMeters)
                mx.set_control_number(twosigmwavefront, 0.15, Units.NanoMeters)
                mx.set_control_number(ninetyninepointfive, 0.5, Units.NanoMeters)

            elif instr_type in ["1.2", "1.2+", "DynaFiz"]:
                mx.set_control_number(twosigrmspath, 0.06, Units.NanoMeters)
                mx.set_control_number(meanrmspath, 0.15, Units.NanoMeters)
                mx.set_control_number(twosigmwavefront, 0.1, Units.NanoMeters)
                mx.set_control_number(ninetyninepointfive, 0.5, Units.NanoMeters)
        
        else:
            if instr_type in ["USB3", "3.3k", "HDX", "HDX MST"]:
                mx.set_control_number(twosigrmspath, 0.08, Units.NanoMeters)
                mx.set_control_number(meanrmspath, 1, Units.NanoMeters)
                mx.set_control_number(twosigmwavefront, 0.375, Units.NanoMeters)
                mx.set_control_number(ninetyninepointfive, 2.0, Units.NanoMeters)

            elif instr_type in ["1.2k", "2.4k", "1.2+", "HD", "HD MST", "MST+", "DynaFiz"]:
                mx.set_control_number(twosigrmspath, 0.08, Units.NanoMeters)
                mx.set_control_number(meanrmspath, 0.75, Units.NanoMeters)
                mx.set_control_number(twosigmwavefront, 0.25, Units.NanoMeters)
                mx.set_control_number(ninetyninepointfive, 2.0, Units.NanoMeters)

        if instr_type in ["MST+", "HD MST", "HDX MST"]:
            tuning = "Instrument", "Measurement Setup", "Ftpsi", "Geometry", "Tuning Factor"
            mx.set_control_string(tuning, "8x")

    def set_measurement_controls(measurement_type, instr_type):
        camera_modes = {
            "USB3": "1200 x 1200 @ 160Hz",
            "1.2k": "1280 x 1280 @ 130Hz",
            "2.4k": "2480 x 2480 @ 175Hz",
            "1.2+": "1228 x 1228 @ 75Hz (1,1)",
            "3.3k": "3392 x 3392 @ 96Hz",
            "HD": "2304 x 2304 @ 210Hz",
            "HDX": "3392 x 3392 @ 96Hz",
            "DynaFiz": "1472 x 1472 @ 50Hz",
            "HD MST": "2304 x 2304 @ 60Hz",
            "HDX MST": "3392 x 3392 @ 60Hz",
            "MST+": "1472 x 1472 @ 50Hz"
        }
        mx.set_control_string(measure_mode, measurement_type)
        mx.set_control_string(camera_mode, camera_modes[instr_type])
        mx.set_control_number(num_averages, 16, Units.NoUnits)
        mx.set_control_number(modulation, 7, Units.Percent)
        if measurement_type in ["QPSI", "DynaPhase", "QPSI_RING", "WS-QPSI", "WS-QPSI_RING"]:
            mx.set_control_number(shutter_speed, 10, Units.Percent)

    def handle_zoom():
        try:
            curZoom = instrument.get_zoom()
        except Exception as e:
            print(f'Most likely this instrument does not have zooms, this is the error that occured\n{e}')
            return
        
        try:
            instrument.set_zoom(1.0)
        except:
            ui.show_dialog("Please set zoom to minimum zoom.", ui.DialogMode.message_ok)

    set_common_controls(measurement_type, instr_type)

    if instr_type in ["USB3", "1.2k", "2.4k", "1.2+", "3.3k", "HD", "HDX", "DynaFiz", "HD MST", "HDX MST", "MST+"]:
        if measurement_type in ["PSI", "PSI_RING", "QPSI", "QPSI_RING", "DynaPhase", "FTPSI", "FTPSI_RING", "WS-QPSI", "WS-QPSI_RING"]:
            set_measurement_controls(measurement_type, instr_type)
            handle_zoom()
            if measurement_type in ["PSI_RING", "QPSI_RING", "FTPSI_RING", "WS-QPSI_RING"]:
                mx.set_control_string(source_mode, "Ring")
            else:
                mx.set_control_string(source_mode, "Spot")
            num_measures = 36

    # Set tolerance for DynaPhase
    tol = 0.08 if measurement_type == "DynaPhase" else 0.06
    return num_measures, tol


def check_centroid(centroid_x_arr, centroid_y_arr, centroid_x_s_arr, centroid_y_s_arr) -> bool:
    """Check to see if the centroid's x/y position and size in x/y stay within +-2 pixels.
    Function takes in four arrays and checks if the values are within the specified range for each item in each array.

    Args:
        centroid_x_arr (list): Array of centroid x positions.
        centroid_y_arr (list): Array of centroid y positions.
        centroid_x_s_arr (list): Array of centroid x sizes.
        centroid_y_s_arr (list): Array of centroid y sizes.

    Returns:
        bool: True if all centroid values are within +-2 pixels, False otherwise.
    """
    
    def within_one_pixel(value, reference):
        return abs(value - reference) <= 2
    
    return all(within_one_pixel(x, centroid_x_arr[0]) for x in centroid_x_arr) and \
           all(within_one_pixel(y, centroid_y_arr[0]) for y in centroid_y_arr)

def settle():
    """
    This function waits for 5 minutes before returning True.
    """
    start = time.time()
    while True:
        if time.time() - start >= 300:
            break
    return True

def repeatability(measurement_array, instr_type):
    start = time.time()
    global sendto

    """
    Perform repeatability testing for a given measurement array and instrument type.

    Args:
        measurement_array (list): List of measurement types to be tested.
        instr_type (str): Type of instrument used for testing.

    Returns:
        None
    """

    #ui.get_tab("Analysis").get_group("Acceptance Test").get_container("Repeatability Test").show()

    ui.show_dialog("Set up a cavity with QA Standard 4% T.F. and 6'' R.F.\nThe R.F. should be within 10mm of the T.F", ui.DialogMode.message_ok)
    ui.show_dialog("Place diffuse Beam Block/Deflector after RF to avoid any back reflections!!", ui.DialogMode.message_ok)
    ui.show_dialog("Tilt the RF to introduce 20-30 fringes for focus.\nAdjust the focus such that the fringes are crisp.", ui.DialogMode.message_ok)
    ui.show_dialog("Tilt the RF to null the cavity. Allow cavity to acclimate for 5 minutes.", ui.DialogMode.message_ok)

    res_path = ("Instrument", "Lateral Resolution")

    test = mx.get_result_number(res_path, unit=Units.MilliMeters)

    if math.isnan(test):
        ui.show_dialog("Running initial measurement for lateral calibration...", ui.DialogMode.message_ok)
        measurement_type = measurement_array[0]
        #set settings
        #num_measures, tol = set_settings(measurement_type, instr_type)
        #do initial measurement for lateral calibration
        instrument.auto_light_level()
        instrument.measure()
        #for non MST instruments... but it used the same path both times?
        if instr_type != "HD MST" and instr_type != "HDX MST":
            size_x = ("Analysis", "Surface", "Size X")
        else:
            size_x = ("Analysis", "Surface", "Size X")
        msg = ui.show_input_dialog("What is the size of the part under test for lateral calibration in mm?", "0", ui.DialogMode.message_ok)
        if msg is None:
            pass
        float(msg)
        lat_cal = float(msg) / mx.get_result_number(size_x, unit=Units.Pixels)
        instrument.set_cam_res(lat_cal, Units.MilliMeters)

    auto_aperture = ("Analysis", "Surface Data Processing", "Auto Aperture (1)")
    mx.set_sequence_step_status(auto_aperture, True)

    aa_percent = ("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter %")
    mx.set_control_string(aa_percent, 95)

    if instr_type in ["HD MST", "HDX MST", "MST+"]:
        wsqpsi_length()
        #TODO: turn off auto light level for MSTs
        
    #get measurement type
    for measurement_type in measurement_array:
        if "Dynaphase" in measurement_array:
            if zygo.dynaphase.is_calibration_required():
                ui.show_dialog("Please run through dynaphase calibration.", ui.DialogMode.message_ok)
                quit()

            measurement_type = i
            print(i)

        #set settings
        num_measures, tol = set_settings(measurement_type, instr_type)

        measure_mode = ("Instrument", "Measurement Setup", "Measure Mode")
        mx.set_control_string(measure_mode, measurement_type)

        instr_sn = instrument.get_system_serial_number()

        path = "C:\\{0}\\Manufacturing ATP\\Repeatability\\{1}".format(instr_sn, measurement_type)
        if not os.path.exists(path):
            os.makedirs(path)

        path = create_old(path, measurement_type)

        pv = ("Analysis", "Surface", "PV")
        rms = ("Analysis", "Surface", "RMS")


        list_pv = []
        list_rms = []

        cx = ("Raw Data", "Centroid X")
        cy = ("Raw Data", "Centroid Y")

        cxs = ("Raw Data", "Size X")
        cxy = ("Raw Data", "Size Y")

        list_centroid_x = []
        list_centroid_y = []

        list_centroid_x_s = []
        list_centroid_y_s = []

        list_pv_mean = []

        print("Num Measure: {0}       Tolerance: {1}".format(num_measures, tol))

        for i in range(num_measures):
            if measurement_type in ["DynaPhase"]:
                zygo.dynaphase.DynaPhaseSingle.start()
            else:
                instrument.measure()
            mx.save_data(path + "\\{trial}_{type}_{serialnum}.datx".format(trial=i, type = measurement_type, serialnum=instrument.get_system_serial_number()))
            #mx.save_signal_data(path + "\{trial}_{type}_{serialnum}.{type}x".format(trial=i, type = measurement_type, serialnum=instrument.get_system_serial_number()))
            pv_value = mx.get_result_number(pv, unit=Units.NanoMeters)
            rms_value = mx.get_result_number(rms, unit=Units.NanoMeters)
            list_pv.append(pv_value)
            list_rms.append(rms_value)
            print("PV: {pv}nm, RMS: {rms}nm".format(pv=pv_value, rms=rms_value))
            centroid_x = mx.get_result_number(cx, unit=Units.Pixels)
            centroid_y = mx.get_result_number(cy, unit=Units.Pixels)
            size_x = mx.get_result_number(cxs, unit=Units.Pixels)
            size_y = mx.get_result_number(cxy, unit=Units.Pixels)
            list_centroid_x.append(centroid_x)
            list_centroid_y.append(centroid_y)
            list_centroid_x_s.append(size_x)
            list_centroid_y_s.append(size_y)

            #check to see if centroid is the same
            if not check_centroid(list_centroid_x, list_centroid_y, list_centroid_x_s, list_centroid_y_s):
                msg = ui.show_dialog("Centroid has changed. Confirm cavity and click 'yes' to rerun. Click 'no' to quit.", ui.DialogMode.confirm_yes_no)
                #rerun repeatability test
                if msg:
                    ui.show_dialog("Please allow 5 minutes for cavity to settle.", ui.DialogMode.message_ok)
                    repeatability(measurement_array, instr_type)
                else:
                    quit()
        j = 0
        while True:
            if j == 300:
                with open(fr'C:\\{instr_sn}\\SavedData.csv', 'r') as file:
                    reader = csv.reader(file)
                    for row in reader:
                        rewrite.append(row)
                for rows in rewrite:
                    if 'email' in row[0]:
                        sendto = row[1]
                s = smtplib.SMTP('smtp.gmail.com', 587)
                s.starttls()
                sender = 'ATP.Notifications@gmail.com'
                s.login(sender, 'swuc dlqo aucc anhj') # need an email which will alwasy be active which we know the password for
                s.sendmail(sender, sendto, 'Repeatability Failed:\nHit number of measurement limit.')
                s.quit()
                break
            
            print("List PV: {pv}".format(pv=list_pv))
            print("List RMS: {rms}".format(rms=list_rms))

            measurement_type_path = "Instrument", "Wavefront Test", "Output Prefix"

            input_dir_path = "Instrument", "Wavefront Test", "Input Folder"
            output_dir_path = "Instrument", "Wavefront Test", "Output Folder"
            ninetyfive_path = "Instrument", "Wavefront Test", "95% Auto Aperture Mask"

            mx.set_control_string(measurement_type_path, measurement_type)
            mx.set_control_string(input_dir_path, path) 
            mx.set_control_string(output_dir_path, path + r"\Reports")
            mx.set_control_bool(ninetyfive_path, True)

            dict_of_results = ui.run_wavefront_test() 

            for key, value in dict_of_results.items():
                print(key, value)
            
            rewrite = []
            if (dict_of_results["simple_pass"] and dict_of_results["wavefront_pass"] and dict_of_results["pixel_pass"]):
                # put the three numbers that are being checked into the CSV that was made in the interfereometer report gen script
                # TODO this might be done?
                givenFunc = 'Repeatable'
                newVals = [dict_of_results["simple_2sigma"], dict_of_results["wavefront_mean"] , dict_of_results["wavefront_2sigma"], dict_of_results["pixel_deviation"]]
                # read data
                with open(fr'C:\\{instr_sn}\\SavedData.csv', 'r') as file:
                    reader = csv.reader(file)
                    for row in reader:
                        rewrite.append(row)
                # changed data 
                changed = False 
                for rows in rewrite:
                    if givenFunc in rows[0]:
                        for val in range(len(newVals)):
                            rows[val+1] = newVals[val]
                        changed = True
                    elif 'email' in row[0]:
                        sendto = row[1]
                if not changed:
                    rewrite.append([givenFunc, *newVals])
                # write data
                with open(fr'C:\\{instr_sn}\\SavedData.csv', 'w', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerows(rewrite)
                break
            
            list_pv.pop(0)
            list_rms.pop(0)
            j+=1
            instrument.measure()
            mx.save_data(path + "\\{trial}_{type}_{serialnum}.datx".format(trial=i+j, type = measurement_type, serialnum=instrument.get_system_serial_number()))
            #mx.save_signal_data(path + "Signal\\{trial}_{type}_{serialnum}.{type}x".format(trial=i+j, type = measurement_type, serialnum=instrument.get_system_serial_number()))
            #delete_oldest(path, num_measures)
            keep_newest(path, num_measures)
            pv_value = mx.get_result_number(pv, unit=Units.NanoMeters)
            rms_value = mx.get_result_number(rms, unit=Units.NanoMeters)
            list_pv.append(pv_value)
            list_rms.append(rms_value)
            print("PV: {pv}nm, RMS: {rms}nm".format(pv=pv_value, rms=rms_value))

            #check to see if centroid is the same
            centroid_x = mx.get_result_number(cx, unit=Units.Pixels)
            centroid_y = mx.get_result_number(cy, unit=Units.Pixels)
            size_x = mx.get_result_number(cxs, unit=Units.Pixels)
            size_y = mx.get_result_number(cxy, unit=Units.Pixels)
            list_centroid_x.append(centroid_x)
            list_centroid_y.append(centroid_y)
            list_centroid_x_s.append(size_x)
            list_centroid_y_s.append(size_y)

            if not check_centroid(list_centroid_x, list_centroid_y, list_centroid_x_s, list_centroid_y_s):
                msg = ui.show_dialog("Centroid has changed. Confirm cavity and click 'yes' to rerun. Click 'no' to quit.", ui.DialogMode.confirm_yes_no)
                #rerun repeatability test
                if msg:
                    ui.show_dialog("Please allow 5 minutes for cavity to settle.", ui.DialogMode.message_ok)
                    repeatability(measurement_array, instr_type)
                else:
                    quit()
        ui.print(ui.PrintMode.Workspace, "C:\\ProgramData\\Zygo\\Test\\ATP\\{0}".format(measurement_type))

    try:
        instrument.unlock_zoom()
    except:
        pass

    #exit script
    end = time.time()

    # sending an email
    s = smtplib.SMTP('smtp.gmail.com', 587)
    s.starttls()
    sender = 'ATP.Notifications@gmail.com'
    s.login(sender, 'swuc dlqo aucc anhj') # need an email which will alwasy be active which we know the password for
    s.sendmail(sender, sendto, 'Repeatability Passed.')
    s.quit()

    msg = ui.show_dialog(f"Repeatability Test Complete\nIn {(end-start):.5} seconds.", ui.DialogMode.message_ok)
    #open up Test/ATP folder
    os.startfile(path)
    quit()

#blank label
label = ttk.Label(window, text="")
label.grid(column=0, row=5)

#define button for PSI Repeatability
PSI_button = ttk.Button(window, text="Start Repeatability", command=lambda: repeatability(measurement_types_array, instrument_type.get()))
PSI_button.grid(column=1, row=6)

PSI_button.bind("<Button-1>", lambda event: get_measurement_types())

window.mainloop()