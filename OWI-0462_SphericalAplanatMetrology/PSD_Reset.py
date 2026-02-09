"""
Script to return surface processing to a nominal state after PSD evaluation.
Called from Custom Workspace button in OWI-0340.appx

W. Martino and N. Austin
10/13/22
"""
from zygo.core import *
#from zygo.abort import abort
from zygo.units import Units
from zygo import mx #, ui
#from zygo import instrument, motion, systemcommands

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