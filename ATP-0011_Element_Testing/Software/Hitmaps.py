# -*- coding: utf-8 -*-

# Created on Thu Nov  9 14:39:00 2023

# @author: Ethan Smith, w/ help from Will Martion & Antonio Tran

from zygo.core import *
from zygo.abort import abort
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, motion, systemcommands
from tkinter import *
from tkinter import ttk
from partNumsAndInfo import null_surface_processing
    
def createHitmap(snBool):
    
    # Get part serial number
    if snBool == True:
        serial_path = "System", "Info", "Part Serial Number"
        serial_number = mx.get_attribute_string(serial_path)
    
    # Get the part number
    partNum_path = "System", "Info", "Part Number"
    part_num = mx.get_attribute_string(partNum_path)
    
    # Set the controls for the saving of the Fit and Res files
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), True)
    
    mx.analyze()
        
    # Get the directory of the FA.datx file
    folder_path = "System", "System", "Load", "Data File Full Path"
    data_path = mx.get_attribute_string(folder_path)
    data_string = data_path.replace('\\', '/')
    # Remove the last path element (the FA.datx file)
    data_string = data_string.rsplit('/', 1)[0]
    
    # Navigate to PVr tab
    ui.get_tab("Analysis").get_group("Surface").get_container("PVr").show()
    # Ensure PVr is ON
    mx.set_control_bool(("Analysis", "PVr", "Enable PVr"), True)
    
    # Save the Fit and Res files to the current working directoy (where the FA
    # data file is)
    fit_plot = "Analysis", "Surface", "PVr", "PVr Tool Panel", "Fit"
    Fit = ui.get_control(fit_plot).save_data(data_string + f'/sn{serial_number}_Fit.datx') # Define output directory
    
    res_plot = "Analysis", "Surface", "PVr", "PVr Tool Panel", "Residual"
    Res = ui.get_control(res_plot).save_data(data_string + f'/sn{serial_number}_Res.datx') # Define output directory
    
    
    # Load Fit file and apply surface processing
    if snBool == True: mx.load_data(data_string + f'/sn{serial_number}_Fit.datx')
    else: mx.load_data(data_string + f'/{pd_number}_Fit.datx')
    
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Add (1)"), True)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), True)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), True)
    
    mx.set_control_string(("Analysis", "Surface Data Processing", "Add (1)", "Add File"), data_string + f'/sn{serial_number}_Res.datx')
    mx.set_control_string(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Dimension"), "Percent")
    mx.set_control_string(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter %"), "99.3")
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 0 0"), True)
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 1 1"), True)
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 1 -1"), True)
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove 2 0"), True)
    mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "Filter Type"), "FFT")
    mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "FFT Filter"), "Low Pass")
    mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "FFT Type"), "FFT Fixed")
    mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "FFT Preprocessing"), "Cylinder Fill")
    mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "FFT Mode"), "Period")
    mx.set_control_string(("Analysis", "Surface Data Processing", "Filter (1)", "FFT Short Period"), "4.00")
    mx.set_control_bool(("Analysis", "Surface Data Processing", "Filter (1)", "Trim"), False)
    
    mx.analyze()
    
    # Save processed data as PDXXXXXX_snXXX_Hitmap.dat (legacy data)
    # and upload it to current working directory and the proper IBF
    # directory
    hitmap_final = "Analysis", "Surface", "PVr", "PVr Tool Panel", "Input"
    if snBool == True: hitmap = ui.get_control(hitmap_final).save_data(f'{data_string}/{pd_number}_sn{serial_number}_Hitmap.dat')
    else: hitmap = ui.get_control(hitmap_final).save_data(f'{data_string}/{pd_number}_Hitmap.dat')
    
    dir_1 = r'\\zygocorp\Manufacturing\Richmond\IBF\4in f3.3 TS\6024-2302-05'
    dir_2 = r'\\zygocorp\Manufacturing\Richmond\IBF\4in f1.5 TS\6024-2300-05'
    
    if optic_choice == choices[0]:
        output_directory = dir_1
    elif optic_choice == choices[1]:
        output_directory = dir_2
    
    if snBool == True: hitmap_IBF = ui.get_control(hitmap_final).save_data(f'{output_directory}/{pd_number}_sn{serial_number}_Hitmap.dat')
    else: hitmap_IBF = ui.get_control(hitmap_final).save_data(f'{output_directory}/{pd_number}_Hitmap.dat')

# Function to close the NOTE window and open the SN query window 
def destroy_NOTE():
    note_window.destroy()
    pd_input_window.deiconify()

# Function to store the PD number
def store_PDnum():
    global pd_number
    pd_number = text_box.get()
    pd_input_window.destroy()
    sn_query_window.deiconify()
    #print("PD Number:", pd_number)
    
def yes_pressed():
    sn_query_window.destroy()
    createHitmap(True)
    
def no_pressed():
    sn_query_window.destroy()
    createHitmap(False)

# Create the NOTE window
note_window = Tk()
note_window.title("NOTE")
note_window.geometry("300x120")
note_label = Label(note_window, text="Please ensure the FA data file " + 
                   "is loaded before proceeding",
                   wraplength=280, justify="center")
note_label.pack(pady=10)
open_hitmap_button = Button(note_window, text="Continue", command=destroy_NOTE)
open_hitmap_button.pack(pady=10)

# Create the PD input window
pd_input_window = Tk()
pd_input_window.title('PD Input')
pd_input_window.geometry("300x150")
pd_input_window.iconify()

pd_label = Label(pd_input_window, text="Please enter the PD number " + 
                 "in the box below")
pd_label.pack(pady=10)
text_box = Entry(pd_input_window, width=30)
text_box.pack()
submit_button = Button(pd_input_window, text="Submit", command=store_PDnum)
submit_button.pack(pady=10)

# Drop down menu
optics = StringVar(pd_input_window)
choices = ['4" f/3.3 Ultrasphere', '4" f/1.5 Ultrasphere']
optics.set(choices[0])

menu = OptionMenu(pd_input_window, optics, *choices)
menu.pack()

# setting a default value for optic choice
optic_choice = choices[0]

# Function to handle dropdown change
def on_dropdown_change(*args):
    global optic_choice
    optic_choice = optics.get()

# Create a SN query window 
sn_query_window = Tk()
sn_query_window.title('NOTE')
sn_query_window.geometry("300x150")
sn_query_window.iconify()

sn_label = Label(sn_query_window, text="Does your part have a serial number?",
                 wraplength=280, justify="center")
sn_label.pack(pady=10)
yes_sn = Button(sn_query_window, text="Yes", command=lambda: [null_surface_processing(), createHitmap(True)])
yes_sn.pack(pady=10)
no_sn = Button(sn_query_window, text="NO", command=lambda: [null_surface_processing(), createHitmap(False)])
no_sn.pack(pady=10)

# Callback function when dropdown value changes
optics.trace("w", on_dropdown_change)


mainloop()
