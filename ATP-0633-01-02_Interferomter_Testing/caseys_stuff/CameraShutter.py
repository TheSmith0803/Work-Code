from zygo.core import * 
from zygo.abort import abort 
from zygo.units import Units 
from zygo import mx, ui, fiducials, recipe, slices 
from zygo import instrument, motion, pattern 
from zygo import systemcommands, masks 
# from zygo import mst, vfa
import os, sys, math, csv, shutil, time 
from datetime import datetime

path = r"C:\\"
files = os.listdir(path)
fullSN = instrument.get_system_serial_number()
SN = fullSN.split('-')[-1]

settingspath = ""
savepath = ""
LLsavepath = ""

settingsfiles = {
        "5pct":"\\QF_Shutter_5pct.setx",
        "10pct":"\\QF_Shutter_10pct.setx",
        "100pct":"\\QF_Shutter_100pct.setx"
        }

for file in files:
    if SN in file:
        settingspath = path + file + r"\\Settings Files"
        savepath = path + file + r"\\Manufacturing ATP\\Camera Shutter Check"
        print(savepath)

for key, value in settingsfiles.items():
    assigned_key = key
    assigned_value = value
    mx.load_settings(settingspath + assigned_value)
    instrument.measure()
    mx.save_data(savepath + r"\\" + fullSN + r"Shutter" + assigned_key + ".datx")


    
