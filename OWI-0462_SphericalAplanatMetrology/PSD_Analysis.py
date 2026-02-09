"""
Script to analyze surface PSD per Zygo Doc OWI-0340
Called from Custom Workspace button in OWI-0340.appx

input argument is xNIF spec limit line.

W. Martino and N. Austin
10/11/22
"""
from zygo.core import *
#from zygo.abort import abort
from zygo.units import Units
from zygo import mx #, ui
#from zygo import instrument, motion, systemcommands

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