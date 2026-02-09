# This python script is here simply to hold data about part numbers.
from zygo.core import *
from zygo import instrument, ui, mx
from datetime import date
import csv

#function to turn off all surface processing steps
def null_surface_processing():
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Add (1)"), False)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Subtract (1)"), False)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Edge Trim (1)"), False)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Auto Aperture (1)"), False)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Fit Remove (1)"), False)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Filter (1)"), False)
    mx.set_sequence_step_status(("Analysis", "Surface Data Processing", "Data Fill (1)"), False)

#function to handle bad measurements
def tryMeasure(message:str="Failed to take measurement. \nPress ok to try again.", Title="Failed measurement", Font=ui.Font("tahoma", 20, ui.Font.FontStyle(3))):
    while True:
        try:
            instrument.measure()
            break
        except Exception as e:
            measureError = ui.show_dialog(message + f"\nException: {e}", ui.DialogMode.message_ok_cancel, title=Title, message_font=Font)
            if measureError == True: continue
            else: exit()

#dict to hold all part info
parts = {}
#different lists to serve data to part dict
part_nums = []
desc = []
fa = []
ca = []

#open and read part info from csv file
with open(r'Aplanat-Data.csv', mode="r") as aplanat_data:
    csv_reader = csv.DictReader(aplanat_data)
    for row in csv_reader:
        if row["Aplanat Part Number"] != '':
            part_nums.append(row["Aplanat Part Number"])
        if row["Description"] != '':
            desc.append(row["Description"])
        if row["FA (mm)"] != '':
            fa.append(float(row["FA (mm)"]))
        if row["CA (mm)"] != '':
            ca.append(float(row["CA (mm)"]))
    #add all the part info to the parts dictionary
    i = 0
    while i < len(part_nums):
        parts[i] = [part_nums[i], desc[i], fa[i], ca[i]]
        i += 1

pn_lastTwo = {
    0: "-01",
    1: "-03",
    2: "-04",
    3: "-05",
}
