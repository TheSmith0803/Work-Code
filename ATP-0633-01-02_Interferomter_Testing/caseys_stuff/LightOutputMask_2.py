from zygo.core import * 
from zygo.abort import abort 
from zygo.units import Units 
from zygo import mx, ui, fiducials, recipe, slices 
from zygo import instrument, motion, pattern 
from zygo import systemcommands, masks 
# from zygo import mst, vfa
import os, sys, math, csv, shutil, time, re
from datetime import datetime

path = r"C:\\"
files = os.listdir(path)
fullSN = instrument.get_system_serial_number()
SN = fullSN.split('-')[-1]

for file in files:
    if SN in file:
        all_masks = masks.Masks()
        maskpath = path + file + r"\\Settings Files\\LightOutput.masx"
        all_masks.load(filename = maskpath)
        print(maskpath)

#sets units to pixels?
pixel = Units(21)

#gets selected camera mode as a string
camrespath = "Instrument", "Measurement Setup", "Camera Mode"
camres = mx.get_control_string(camrespath)
print(camres)

#finds the numbers in the string and converts to an array. then converts selected array elements into numbers
numbers = re.findall(r'\d+', camres)
cameraFOVx = int(numbers[0])
cameraFOVy = int(numbers[1])

#value check
print(cameraFOVx)
print(cameraFOVy)

#performs mask adjustment for all masks. This is cause I don't know how to select a specific mask. works since we only use one mask
mask = masks.Masks()
for m in mask:
    m.resize(cameraFOVx*0.4,cameraFOVy*0.4)
    m.move_absolute(cameraFOVx/2,cameraFOVy/2)
print(mask)

