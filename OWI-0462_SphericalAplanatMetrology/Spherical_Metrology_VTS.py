#-*- coding: utf-8 -*-
#Optical Shop Management System
#Written by Antonio Tran
#Snippets taken from William Martino and Nate Austin

#Version 1.0.0, 8/15/2023: Initial release with basic functionality for radius and figure measurements.

from zygo import core
from zygo import mx, ui
from zygo import instrument, motion
from zygo.units import Units
from zygo import slices
#from zygo import Units
import zygo.core as c
import zygo.systemcommands as sc
import zygo


import os
import tkinter as tk
from tkinter import filedialog
import csv


#change this path later
network = r"\\midfile01\Departments\Optics\OPT_SHOP\Zygo_Standard\Mx_Settings\Scripts\optics.csv"
OPTIONS = []
PARTDESC = []
TSPHERE = []
TESTDIAMETER = []
ROC = []
TOLROCHI = []
TOLROCLO = []
TOLPVRHI = []
PRTCLRAPT = []

with open(network, "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        OPTIONS.append(row["Optic"])
        PARTDESC.append(row["Optic Description"])
        TSPHERE.append(row["T-sphere #"]) #t-sphere is same as F-num
        TESTDIAMETER.append(row["Test Diameter"])
        ROC.append(row["Nominal RoC"])
        TOLROCHI.append(row["Tol RoC Hi"])
        TOLROCLO.append(row["Tol RoC Lo"])
        TOLPVRHI.append(row["Tol PVr Hi"])
        PRTCLRAPT.append(row["Part Clear Aperture"])

choices = ["Radius", "Figure"]
choices_motion = ["Manual", "Semi-Auto"]
####################################################################################
################# CHANGE THE FOLLOWING PATH FOR OUTPUT FOLDER ######################

archive_folder_base = r"\\midfile01\Departments\Optics\OPT_SHOP\Zygo_Standard"
#archive_folder_base = r"C:\Users\avtran\Desktop\test"

################# CHANGE THE FOLLOWING PATH FOR OUTPUT FOLDER ######################
####################################################################################

class Window():
    objective = ""

    def __init__(self):
        self.root = tk.Tk()
        #set the size of the window
        self.root.geometry("300x210")
        self.root.title("Optical Shop Tool")
        #Define lists for tests to be performed
        #define dropdown menu
        self.category1 = tk.StringVar(self.root)
        self.category2 = tk.StringVar(self.root)
        self.category3 = tk.StringVar(self.root)

        dropdown1 = tk.OptionMenu(self.root, self.category1, *OPTIONS)
        dropdown1.grid(row=0, column=0, padx=20, pady=5)
        self.category1.set("Select Optic")

        dropdown2 = tk.OptionMenu(self.root, self.category2, *choices)
        dropdown2.grid(row=0, column=1)
        self.category2.set("Select Test")

        #define label and option menu for motion type
        dropdown_motion = tk.OptionMenu(self.root, self.category3, *choices_motion)
        dropdown_motion.grid(row=4, column=0, pady=6)
        self.category3.set("Motion")

        #define label and text box for serial number
        label1 = tk.Label(self.root, text="Serial Number")
        label1.grid(row=1, column=0, pady=10)
        self.serial = tk.Entry(self.root)
        self.serial.grid(row=1, column=1)

        #define label and text box for technician name
        label2 = tk.Label(self.root, text="Technician Name")
        label2.grid(row=2, column=0, pady=10)
        self.tech = tk.Entry(self.root)
        self.tech.grid(row=2, column=1)

        #define label and text box for measured diameter
        label3 = tk.Label(self.root, text="Measured Diameter")
        label3.grid(row=3, column=0, pady=10)
        self.diameter = tk.Entry(self.root)
        self.diameter.grid(row=3, column=1)


        self.category2.trace("w", self.update_textbox)
        self.update_textbox()

        #define button to start test
        button1 = tk.Button(self.root, text="Start Test", command=self.start)
        button1.grid(row=4, column=1, pady=6)


        self.root.mainloop()

    def retrieve_input(self):
        self.input1 = self.serial.get()
        self.input2 = self.tech.get()
        self.input3 = self.diameter.get()
        self.input4 = self.category3.get()
        return self.input1, self.input2, self.input3, self.input4

    def set_objective(self):
        if self.category1.get() == "Select Optic":
            ui.show_dialog("Please select an Optic", ui.DialogMode.message_ok)
            raise ValueError("Please select an Optic")
        self.objective = self.category1.get()
        self.index = OPTIONS.index(self.objective)
        self.mode = self.category2.get()
        return self.index, self.mode
    
    def create_dir(self):
        self.retrieve_input()
        self.set_objective()
        #see if serial number is empty
        if self.input1 == "":
            ui.show_dialog("Serial Number is empty", ui.DialogMode.message_ok)
            raise ValueError("Serial Number is empty")
        if self.category2.get() == "Select Test":
            ui.show_dialog("Please select a Mode", ui.DialogMode.message_ok)
            raise ValueError("Please select a Mode")
        serial_number_folder = archive_folder_base + "\\" + self.objective + "\\" + self.input1 + "\\" + self.mode
        i = 1

        while True:
            folder_name = f"{self.input1}_{i}"
            self.network = os.path.join(serial_number_folder, folder_name)

            if not os.path.exists(self.network):
                os.makedirs(self.network, exist_ok=True)
                return self.network

            i += 1

    def start(self):
        input1, input2, input3 , input4 = self.retrieve_input()
        index, mode = self.set_objective()
        network = self.create_dir()
        main(input1, input2, input3, index, mode, network, input4)

    def update_textbox(self, *ARGS):
        self.selected_option = self.category2.get()
        if self.selected_option == "Figure":
            self.diameter.config(state=tk.NORMAL)
        else:
            self.diameter.config(state=tk.DISABLED)




    def quit(self):
        self.root.destroy()

#Credits to Nate Austin and William Martino for the following functions: PSD_Analysis, PSD_Reset
def PSD_Reset():
    #Set processing sequence options
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
    mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Polynomial"), 'Zernike Fringe')

    #Enumerate all ZFR terms to turn off except for Piston, Tilt, and Power (ZFR 0-3)
    ZFROrder = ('0 0', '1 1', '1 -1', '2 0', '2 2', '2 -2', '3 1', '3 -1', '4 0', '3 3', '3 -3', '4 2', '4 -2', '5 1', '5 -1', '6 0', '4 4', '4 -4', '5 3', '5 -3', '6 2', '6 -2', '7 1', '7 -1', '8 0', '5 5', '5 -5', '6 4', '6 -4', '7 3', '7 -3', '8 2', '8 -2', '9 1', '9 -1', '10 0', '12 0')
    for order in enumerate(ZFROrder[4:]):
        mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove {}".format(order[1])), False)

    mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Fringe Order"), 'Fourth')

    mx.analyze()

def PSD_Analysis():
    #Define Units
    mmUnit = Units.MilliMeters
    LimitUnit = Units.AngstromSquaredMicroMeters

    #Set processing sequence options
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), False)
    mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Polynomial"), 'Zernike Fringe')
    mx.set_control_string(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Fringe Order"), 'Twelfth')

    #Enumerate 37 ZFR terms to Remove all
    ZFROrder = ('0 0', '1 1', '1 -1', '2 0', '2 2', '2 -2', '3 1', '3 -1', '4 0', '3 3', '3 -3', '4 2', '4 -2', '5 1', '5 -1', '6 0', '4 4', '4 -4', '5 3', '5 -3', '6 2', '6 -2', '7 1', '7 -1', '8 0', '5 5', '5 -5', '6 4', '6 -4', '7 3', '7 -3', '8 2', '8 -2', '9 1', '9 -1', '10 0', '12 0')
    for order in enumerate(ZFROrder):
        mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", "Zernike Remove {}".format(order[1])), True)

    #Set PSD limit line using input argument 
    PSDVarA = 4.48
    PSDVariableAPath = ("Analysis", "PSD", "PSD A", "Psd", "Limit Constant (A)")
    mx.set_control_number(PSDVariableAPath, PSDVarA, LimitUnit.name)

    #Set Spatial Frequency limits
    LatResPath = ("Instrument", "Measurement Setup", "Lateral Resolution")
    SizeXPath = ("Analysis", "Surface", "Size X")
    PSDVariableCPath = ("Analysis", "PSD", "PSD A", "Psd", "Limit Line Low")
    PSDVariableDPath = ("Analysis", "PSD", "PSD A", "Psd", "Limit Line High")
    LatRes = 3 * mx.get_attribute_number(LatResPath, mmUnit)
    SizeX = mx.get_result_number(SizeXPath, mmUnit) / 3
    mx.set_control_number(PSDVariableCPath, LatRes, mmUnit.name)
    mx.set_control_number(PSDVariableDPath, SizeX, mmUnit.name)


    mx.analyze()

def radius(option, description, tsphere, testdia, roc, tolrochi, tolroclo, serial, operator, network, motion_type):
    ui.get_tab("Measurement").show()
    part = "Instrument", "Measurement Setup", "Info", "Part Number"
    desc = "System", "Info", "Part Description"
    testdiam = "Radius Scale", "Finished Surface Aperture"
    roc1 = "Radius Scale", "Nominal Radius of Curvature"
    fnum = "Instrument", "Measurement Setup", "TS f-number"
    serialnum = "System", "Info", "Part Serial Number"
    operatorn = "System", "Info", "Operator Name"
    roctol = "Radius Scale", "Radius of Curvature"

    settings_path = r"\\midfile01\Departments\Optics\OPT_SHOP\Zygo_Standard\Mx_Settings\Radius.setx"
    mx.load_settings(settings_path)

    motion = "Radius Scale", "Slide Motion"
    mx.set_control_string(motion, motion_type)

    mx.set_control_string(part, option)
    mx.set_control_string(desc, description)
    mx.set_control_number(testdiam, testdia, unit=Units.MilliMeters)
    mx.set_control_number(roc1, roc, unit=Units.MilliMeters)
    mx.set_control_number(fnum, tsphere)
    mx.set_control_string(serialnum, serial)
    mx.set_control_string(operatorn, operator)

    #set the tolerance for the radius of curvature
    mx.set_tolerance(roctol, is_on=True, low= tolroclo, high=tolrochi, unit=Units.MilliMeters)

    #do measurement
    message = "Ensure that the " + tsphere + " T-sphere is installed in the accesory receptacle"
    str(message)
    ui.show_dialog(message, ui.DialogMode.message_ok)
    instrument.measure()

    #save raw data
    mx.save_data(network + "\\" + serial + "_Radius_FA" + ".datx")

    ui.get_tab("Analysis").get_group("Custom").get_container("Radius of Curvature Report").show()
    ui.print(ui.PrintMode.Workspace, network + "\\" + serial + "_RadiusReport" + ".png")





def figure(option, description, measureddia, tolpvrhi, serial, operator, network, tsphere, clear):
    instrument.get_system_type_name()
    ui.get_tab("Measurement").show()

    part = "Instrument", "Measurement Setup", "Info", "Part Number"
    desc = "System", "Info", "Part Description"
    serialnum = "System", "Info", "Part Serial Number"
    operatorn = "System", "Info", "Operator Name"
    pvr = "Analysis", "PVr", "PVr"
    aperture = "Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter"

    settings_path = r"\\midfile01\Departments\Optics\OPT_SHOP\Zygo_Standard\Mx_Settings\Figure.setx"
    mx.load_settings(settings_path)


    mx.set_control_string(part, option)
    mx.set_control_string(desc, description)
    mx.set_control_string(serialnum, serial)
    mx.set_control_string(operatorn, operator)
    mx.set_control_number(aperture, clear, unit=Units.MilliMeters)

    mx.set_tolerance(pvr, is_on=True, high=tolpvrhi, unit=Units.NanoMeters)
    message = "Ensure that the " + tsphere + " T-sphere is installed in the accesory receptacle"
    str(message)
    ui.show_dialog(message, ui.DialogMode.message_ok)

    ui.show_dialog("Ensure the t-sphere is aligned to the optic at catseye.", ui.DialogMode.message_ok)
    ui.show_dialog("Move part to confocal and null fringes.", ui.DialogMode.message_ok)
    ui.show_dialog("Running initial measurement for lateral calibration.", ui.DialogMode.message_ok)

    control = "Instrument", "Measurement Setup", "Number Averages"
    mx.set_control_number(control, 3)

    instrument.measure()

    raw_X = "Raw Data", "Size X"
    data = mx.get_result_number(raw_X, unit=Units.Pixels)

    resolution = float(measureddia)/data

    #In order to set lateral cal res
    instrument.set_cam_res(resolution,unit=Units.MilliMeters)

    mx.set_control_number(control, 64)
    ui.show_dialog("Running final measurement.\nEnsure the part is nulled and settled at confocal.", ui.DialogMode.message_ok)

    instrument.measure()

    #Save full aperture data
    mx.save_data(network + "\\" + serial + "_Figure_FA" + ".datx")

    ui.get_tab("Analysis").show()
    plot = "Analysis", "Surface", "Surface", "3D Surface Data"
    plot_control = ui.get_control(plot)
    plot_control.save_data(network + "\\" + serial + "_Figure_CA" + ".datx")

    #get reports
    ui.get_tab("Analysis").get_group("Custom").get_container("Metrology Report").show()
    ui.print(ui.PrintMode.Workspace, network + "\\" + serial + "_FigureReport" + ".png")
    


    ui.get_tab("Analysis").get_group("Custom").get_container("PSD Analysis").show()
    PSD_Analysis()
    ui.print(ui.PrintMode.Workspace, network + "\\" + serial + "_PSD.png")
    PSD_Reset()



def main(serial, techname, measureddia, index, mode, network, motion_type):
    #open the Spherical_Metrology.appx
    path_to_app = r"\\midfile01\Departments\Optics\OPT_SHOP\Zygo_Standard\Spherical_Metrology.appx"
    if not mx.is_application_open():
        mx.open_application(path_to_app)

    #set the test parameters to the row of the objective selected
    option = OPTIONS[index]
    description = PARTDESC[index]
    tsphere = TSPHERE[index]
    testdia = TESTDIAMETER[index]
    roc = ROC[index]
    tolrochi = TOLROCHI[index]
    tolroclo = TOLROCLO[index]
    tolpvrhi = TOLPVRHI[index]
    prtclrapt = PRTCLRAPT[index]


    if mode == "Radius":
        radius(option, description, tsphere, testdia, roc, tolrochi, tolroclo, serial, techname, network, motion_type)

    elif mode == "Figure":
        figure(option, description, measureddia, tolpvrhi, serial, techname, network, tsphere, prtclrapt)

window = Window()