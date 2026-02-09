from zygo.core import *
from zygo.abort import abort
from zygo.units import Units
from zygo import mx, ui, fiducials, recipe, slices
from zygo import instrument, motion, pattern
from zygo import systemcommands, masks
# from zygo import mst, vfa
import os, sys, math, csv, shutil, time
from datetime import datetime
from zygo import connectionmanager as cm
cm.connect()

rmsval = 9999999999999

trials = 0

while rmsval > 4:

    path = r"C:\\"
    files = os.listdir(path)
    fullSN = instrument.get_system_serial_number()
    SN = fullSN.split('-')[-1]
    #sn = 12-34-348597435
    settingspath = ""
    savepath = ""
    Spherediffsavepath = ""

    for file in files:
        if SN in file:
            settingspath = path + file + r"\\Settings Files"
            savepath = path + file + r"\\Manufacturing ATP\\Sphere Difference Test\\"
            print(savepath)


    aa = ("Analysis", "Surface Data Processing", "Auto Aperture (1)")
    aan = ("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter %")
    mx.set_sequence_step_status(aa, True)
    mx.set_control_number(aan, 98.5, Units.Percent)


    measure_mode = ("Instrument", "Measurement Setup", "Measure Mode")
    averages = ("Instrument", "Measurement Setup", "Number Averages")
    mx.set_control_string(measure_mode, "PSI")
    mx.set_control_string(averages, "16")

    subtract = ("Analysis", "Surface Data Processing", "Subtract (1)")
    mx.set_sequence_step_status(subtract, False)

    instrument.measure()

    serialnum = ("System", "Info", "System Serial Number")
    serial = mx.get_attribute_string(serialnum)

    psipath = savepath + serial + r"_PSI_Sphere.datx"

    plot = ("Measurement", "Measurement", "Surface", "Surface Data")
    ui.get_control(plot).save_data(psipath)

    mx.set_control_string(measure_mode, "QPSI")
    instrument.measure()

    qpsipath = savepath + serial + r"_QPSI_Sphere.datx"
    ui.get_control(plot).save_data(qpsipath)

    subtract = ("Analysis", "Surface Data Processing", "Subtract (1)")
    mx.set_sequence_step_status(subtract, True)

    reference_file = ("Analysis", "Surface Data Processing", "Subtract (1)", "System Reference File")
    mx.set_control_string(reference_file, psipath)

    mx.analyze()

    difference_path = savepath + serial + r"_Difference.datx"
    ui.get_control(plot).save_data(difference_path)

    ui.get_tab("Analysis").get_group("Surface").get_container("Surface").show()

    #mx.load_data(difference_path)

    pvr = ("Analysis", "PVr", "Enable PVr")

    residrms = ("Analysis", "Surface", "RMS")

    rmsval = mx.get_result_number(residrms, Units.NanoMeters)

    print(rmsval)

    trials += 1
    
    if trials > 100:
        ui.show_dialog("Sphere Difference Test failed 100 times", ui.DialogMode.error_ok)
        quit()

if rmsval  < 4:
    ui.get_tab("Analysis").get_group("Surface").get_container("PVr").show()

    mx.set_control_bool(pvr, True)

    mx.analyze()

    ui.print(ui.PrintMode.Workspace, savepath + serial + "PVr_results.png")