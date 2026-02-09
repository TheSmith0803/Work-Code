from zygo import mx
from zygo.units import Units


#Credits to Nate Austin and William Martino for the following functions
def psd_reset():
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

def psd_analysis(psd_arg):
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
    NIFFactor = 2.24
    PSDVarA = float(psd_arg) * NIFFactor
    PSDVariableAPath = ("Analysis", "PSD", "PSD A", "Psd", "Limit Constant (A)")
    mx.set_control_number(PSDVariableAPath, PSDVarA, LimitUnit.name)

    #Set Spatial Frequency limits
    LatResPath = ("Instrument", "Measurement Setup", "Lateral Resolution")
    CameraSize = ("Instrument", "Measurement Setup", "Acquisition", "Camera Width")
    CameraScaleFactor = mx.get_attribute_number(CameraSize, unit=Units.Pixels) / 1000
    SizeXPath = ("Analysis", "Surface", "Size X")
    PSDVariableCPath = ("Analysis", "PSD", "PSD A", "Psd", "Limit Line Low")
    PSDVariableDPath = ("Analysis", "PSD", "PSD A", "Psd", "Limit Line High")
    VariableC = 3 * mx.get_attribute_number(LatResPath, mmUnit) * CameraScaleFactor
    VariableD = mx.get_result_number(SizeXPath, mmUnit) / 3
    mx.set_control_number(PSDVariableCPath, VariableC, mmUnit.name)
    mx.set_control_number(PSDVariableDPath, VariableD, mmUnit.name)


    mx.analyze()
