#-*- coding: utf-8 -*-
#The setup script will import the parts nums and info script to pull data from it.
#All parts will be mentioned by reference
#Written by Ethan Smith

"""

in the dictionary named parts, each item is indexed as follows at each key:
    --> 0: [Part Number, Desc, FA, CA]
    index -->   0 = PN         
                1 = Desc
                2 = FA
                3 = CA
for example, to access the part number of key 3, you would say:
    parts[3][0]

if you wanted the FA value of the part at key 3, you would do this:
    parts[3][2]

part number key guide:

    0 -- 6024-2324-XX
    1 -- 6024-2298-XX
    2 -- 6024-2300-XX
    3 -- 6024-2302-XX
    4 -- 6024-2349-XX
    5 -- 6024-2083-XX
    6 -- 6024-2327-XX
    7 -- 6024-2347-XX
    8 -- 6024-2332-XX
    9 -- 6024-2334-XX
    10 -- 6024-2336-XX
    11 -- 6024-2330-XX

pn_lastTwo dict only has one value associated with each key:

    0: '-01'
    1: '-03'
    2: '-04'
    3: '-05'

"""

from zygo.core import *
from zygo.abort import abort
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument, motion, systemcommands

from datetime import date
import os
import time
import shutil
import partNumsAndInfo as pni
from partNumsAndInfo import tryMeasure
from MxIO import *

#Define Font to be used for Modal Dialogs
Font = ui.Font("tahoma", 20, ui.Font.FontStyle(3))

#import and define some global scope variables
parts = pni.parts
pn_end = pni.pn_lastTwo
desc = pni.desc

#formatting a list for part nums...
getNumAndDesc = [value[0:2] for value in parts.values()]
numAndDesc = {}
temp = []
for item in getNumAndDesc:
    item = '   ||   '.join(item)
    temp.append(item)

for i in range(0, len(getNumAndDesc)):
        numAndDesc[i] = temp[i]

#add an other option for not common aplanats
numAndDesc_list = list(numAndDesc.values())
numAndDesc_list.append('Other')

#define default nif 
nif_multiplier = 2.0

#get pn from user
get_partInfo = ui.show_dropdown_dialog("Please select your part.", numAndDesc_list, ui.DialogMode.message_ok_cancel, title="Part number", message_font=Font)

#conditional for misc elements
if get_partInfo == 12:
    PN = ui.show_input_dialog('Please enter the part number.', '', ui.DialogMode.message_ok, title='Non standard element', message_font=Font)
    SN = ui.show_input_dialog('Please enter the serial number.', '', ui.DialogMode.message_ok, title='Non standard element', message_font=Font)
    desc = ui.show_input_dialog('Please enter the description.', '', ui.DialogMode.message_ok, title='Non standard element', message_font=Font)
    FA = ui.show_input_dialog('Please enter the FA value of your part (diameter).', '', ui.DialogMode.message_ok, title='Non standard element', message_font=Font)
    CA = ui.show_input_dialog('Please enter the CA value of you part.', '', ui.DialogMode.message_ok, title='Non standard element', message_font=Font)
    PVr =ui.show_input_dialog('Please enter the desired PVr specification.', '', ui.DialogMode.message_ok, title='Non standard element', message_font=Font)
    PVr = float(PVr)

    #to determine PVr spec
    if PVr <= 63.28 and PVr >= 31.64:
        PVr_spec = '10W'
    elif PVr <= 31.63 and PVr >= 15.82:
        PVr_spec = '20W'
    elif PVr <= 15.81:
        PVr_spec = '40W'
        nif_multiplier = 0.75
    else:
        PVr_spec = 'less than 10W'
#for all standard aplanats
else:
    get_suffix = ui.show_dropdown_dialog("Please select your suffix.", [value for value in pn_end.values()], ui.DialogMode.message_ok_cancel, title="Part number", message_font=Font)
    SN = ui.show_input_dialog("Please input part identifier. (Serial number, PD number, ect...)", "", ui.DialogMode.message_ok_cancel, title="Serial number", message_font=Font) 

    #store part number info in variables
    pn_start = parts[get_partInfo][0] 
    pn_end = pn_end[get_suffix]

    #store part info in variables
    PN = pn_start[:9] + pn_end
    desc = parts[get_partInfo][1]
    FA = parts[get_partInfo][2]
    CA = parts[get_partInfo][3]

    #print(f"{PN}\n{desc}\n{FA}\n{CA}\n")

    #define PVr value and wavefront
    if get_suffix == 0:
        PVr_spec = '10W'
        PVr = 42
    elif get_suffix == 1 or get_suffix == 2:
        PVr_spec = '20W'
        PVr = 25
    else:
        PVr_spec = '40W'
        PVr = 10
        nif_multiplier = 0.75

#print(f"{PN}\n{desc}\n{FA}\n{CA}\n{PVr_spec}")

#get environmental conditions and apply them
temp = ui.show_input_dialog("Please enter the temperature of the room in celcius.", "", ui.DialogMode.message_ok_cancel, message_font=Font)
humid = ui.show_input_dialog("Please enter the humidity of the room.", "", ui.DialogMode.message_ok_cancel, message_font=Font)
mx.set_control_number(("Environmental", "Temperature"), float(temp), unit=Units.Celsius)
mx.set_control_number(("Environmental", "Relative Humidity"), float(humid), unit=Units.Percent)

#set traceability info
mx.set_control_string(("Instrument", "Measurement Setup", "Info", "Part Number"), PN)
mx.set_control_string(("System", "Info", "Part Description"), desc)
mx.set_control_string(("System", "Info", "Part Serial Number"), SN)

#tryMeasure()

#set lateral resolution
#Size = mx.get_result_number(("Analysis", "Surface", "Size X"), unit=Units.Pixels)
#Resolution = FA / Size
#instrument.set_cam_res(Resolution ,unit=Units.MilliMeters)

#tryMeasure()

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

#enable other surface processing steps
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), True)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), True)
mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), True)
mx.set_control_number(("Analysis", "Surface Data Processing", "Auto Aperture (1)", "Outer Major Diameter"), CA)

#apply processing
mx.analyze()

#get todays date/format for folder
raw_date = str(date.today())
year = raw_date[2:4]
day_month = raw_date[5:]
today = day_month + "-" + year

#set annotation/create working directory
working_dir = os.path.join('\\\\ct-mid-fs09', 'optics', 'OPT_SHOP', 'Zygo_Standard', PN, SN, f"{today}\\")

if not os.path.exists(working_dir):
    os.makedirs(working_dir)
else: 
    pass

text_file_path = working_dir + "test.txt"

#create and format MXIO object
io = MxIO(path=text_file_path, datebool=True, input_dict={
    "PN": PN,
    "SN": SN,
    "Desc": desc,
    "FA": FA,
    "CA": CA,
    "PVr": PVr,
    "PVr Spec": PVr_spec,
    "NIF Multiplier": nif_multiplier,
    "Rotation Amt": 1,
    "Rotation Num": 1,
    "Measurement in progress": 0,
    "Measurement Num": 1,
    "Working Directory": working_dir,
    "Rotation Query": 0,
},)

with open("lastwd.txt", "w") as wd:
    wd.write(working_dir)

os.startfile(text_file_path)

ui.show_dialog("Setup Complete\nPress Start Test to continue.", ui.DialogMode.message_ok, message_font=Font)
