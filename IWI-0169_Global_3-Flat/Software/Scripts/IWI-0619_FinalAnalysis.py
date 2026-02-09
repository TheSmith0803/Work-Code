#-*- coding: utf-8 -*-
#3-flat test final analysis
#Written by Ethan Smith

"""

This script is to handle the data processing for the 3 flat test in Mx

As it stands the script calculates and saves unprocessed data
(surface figure) for the A, B, and C flats.

This process will save two seperate versions of calculated data.
The first calculation uses fiducial alignment, while the 
second calculation does not use fiducial alignment. 

"""

from zygo import core
from zygo import mx, ui
from zygo import instrument, motion
from zygo.units import Units
from zygo import slices
import zygo.core as c
import zygo.systemcommands as sc
import zygo
import re
import os

Font = ui.Font("tahoma", 24, ui.Font.FontStyle(3))

#Get the current working directory
Directory = mx.get_annotation(("Annotations", "Directory:"))
WORKING_DIR = Directory + "Data\\"
Save_DIR = Directory  + "Calc\\"
NoR_WD = Directory + "Mx_NoRotate_Data\\"

if not os.path.exists(Save_DIR):
    os.mkdir(Save_DIR)

if not os.path.exists(NoR_WD):
    os.mkdir(NoR_WD)

print(Directory)
print(WORKING_DIR)
print(Save_DIR + "\n")

#Store all measured cavities in variables
AC_R1 = f'{WORKING_DIR}AC_R1.datx'
AC_R2 = f'{WORKING_DIR}AC_R2.datx'
AC_R3 = f'{WORKING_DIR}AC_R3.datx'
AC_R4 = f'{WORKING_DIR}AC_R4.datx'
AC_R5 = f'{WORKING_DIR}AC_R5.datx'
BC_R5 = f'{WORKING_DIR}BC.datx'
AB = f'{WORKING_DIR}AB.datx'

"""
**************************************************************
******************FID ALIGN CALCULATION***********************
**************************************************************
"""

#Load and average all rotations
mx.load_data(AC_R5)
mx.add_data(AC_R1, use_fiducial_alignment=True)
mx.add_data(AC_R2, use_fiducial_alignment=True)
mx.add_data(AC_R3, use_fiducial_alignment=True)
mx.add_data(AC_R4, use_fiducial_alignment=True)
mx.scale_data(0.2)
mx.save_data(f'{Save_DIR}AriC_Avg.datx')
AriC_avg = f'{Save_DIR}AriC_Avg.datx'              #manual loading and averaging used, mx.load_and_average_data() seems to be buggy...

#Calculate Arv
# AC_R5 - AC_AVG
mx.load_data(AC_R5)
mx.subtract_data(AriC_avg)
mx.save_data(f'{Save_DIR}AC_Avg_RV.datx')
A_rv = f'{Save_DIR}AC_Avg_RV.datx'

#Calculate B ----- 1/2((BC_R5 + AB_flip) - AC_R5flip + (AriC_avg_flip - AriC_avg_flip))

#get AB flip
mx.load_data(AB)
mx.flip_data()
mx.save_data(f'{Save_DIR}AB_flip.datx')
AB_flip = f'{Save_DIR}AB_flip.datx'

#BC_R5 + AB_flip = B_calc_1
mx.load_data(BC_R5)
mx.add_data(AB_flip)
mx.save_data(f'{Save_DIR}B_calc_1.datx')
B_calc_1 = f'{Save_DIR}B_calc_1.datx'

#get AC_R5 flip
mx.load_data(AC_R5)
mx.flip_data()
mx.save_data(f'{Save_DIR}AC_R5_flip.datx')
AC_R5_flip = f'{Save_DIR}AC_R5_flip.datx'

#B_calc_1 - AC_R5_flip = B_calc_2
mx.load_data(B_calc_1)
mx.subtract_data(AC_R5_flip)
mx.save_data(f'{Save_DIR}B_calc_2.datx')
B_calc_2 = f'{Save_DIR}B_calc_2.datx'

#get AriC_avg flip
mx.load_data(AriC_avg)
mx.flip_data()
mx.save_data(f'{Save_DIR}AriC_avg_flip.datx')
AriC_avg_flip = f'{Save_DIR}AriC_avg_flip.datx'

#AriC_avg_flip - AriC_avg = B_calc_3
mx.load_data(AriC_avg_flip)
mx.subtract_data(AriC_avg)
mx.save_data(f'{Save_DIR}B_calc_3.datx')
B_calc_3 = f'{Save_DIR}B_calc_3.datx'

#1/2(B_calc_2 + B_calc_3) = B
mx.load_data(B_calc_2)
mx.add_data(B_calc_3)
mx.scale_data(0.5)
#mx.rotate_data(180, Units.Degrees, False) #Metrology lab camera is physically rotated 180 degrees
mx.save_data(f'{Save_DIR}B.datx')
B = f'{Save_DIR}B.datx'

#Use B to calculate A ----- AB - B_flip = A

#get B flip
mx.load_data(B)
mx.flip_data()
mx.save_data(f'{Save_DIR}B_flip.datx')
B_flip = f'{Save_DIR}B_flip.datx'

mx.load_data(AB)
mx.subtract_data(B_flip)
#mx.rotate_data(180, Units.Degrees, False) #Metrology lab camera is physically rotated 180 degrees
mx.save_data(f'{Save_DIR}A.datx')
A = f'{Save_DIR}A.datx'

#Use B to calculate C ----- BC288 - B = C
mx.load_data(BC_R5)
mx.subtract_data(B)
mx.save_data(f'{Save_DIR}CofB.datx')
CofB = f'{Save_DIR}CofB.datx'

#Use A to calculate C ----- AC288 - A = C
mx.load_data(AC_R5)
mx.subtract_data(A)
mx.save_data(f'{Save_DIR}CofA.datx')
CofA = f'{Save_DIR}CofA.datx'

#Average the 2 C files together
mx.load_data(CofA)
mx.add_data(CofB)
mx.scale_data(0.5)
#mx.rotate_data(180, Units.Degrees, False) #Metrology lab camera is physically rotated 180 degrees
mx.save_data(f'{Save_DIR}C.datx')
C = f'{Save_DIR}C.datx'

#Calibration Check
mx.load_data(BC_R5)
mx.subtract_data(B)
mx.subtract_data(C)
mx.save_data(f'{Save_DIR}Diff.datx')
Diff = f'{Save_DIR}Diff.datx'

"""
**********************************************************
******************NO ROTATION OR FID**********************
******************ALIGN CALCULATION***********************
**********************************************************
"""

#Load and average all rotations (get AC_ROT_AVG)
mx.load_and_average_data((AC_R5, AC_R2, AC_R3, AC_R4, AC_R1), 100, False) #A-ri C0 --- Also, for some reason I never had a problem with this method here...
mx.save_data(f"{NoR_WD}AC_ROT_AVG.datx")
AC_ROT_AVG = f"{NoR_WD}AC_ROT_AVG.datx"
#Calculate Arv (get C_ROT_VAR)
mx.load_data(AC_R5) 
mx.subtract_data(AC_ROT_AVG)
mx.save_data(f'{NoR_WD}C_ROT_VAR.datx')
C_ROT_VAR = f'{NoR_WD}C_ROT_VAR.datx'

#Flip flats
#Flip C_ROT_VAR
mx.load_data(C_ROT_VAR)
mx.flip_data()
mx.save_data(f'{NoR_WD}C_ROT_VAR_Xflip.datx')
C_ROT_VAR_Xflip = f'{NoR_WD}C_ROT_VAR_Xflip.datx'

#Flip BC_R5
mx.load_data(BC_R5)
mx.flip_data()
mx.save_data(f'{NoR_WD}BC_R5_Xflip.datx')
BC_R5_Xflip = f'{NoR_WD}BC_R5_Xflip.datx'

#CALC FLATS
#CALC A
mx.load_data(C_ROT_VAR_Xflip)
mx.subtract_data(C_ROT_VAR)
mx.add_data(AC_R5)
mx.subtract_data(BC_R5_Xflip)
mx.add_data(AB)
mx.scale_data(0.5)
mx.save_data(f'{NoR_WD}A.datx')
A = f'{NoR_WD}A.datx'

#CALC C
mx.load_data(AC_R5)
mx.subtract_data(A)
mx.save_data(f'{NoR_WD}C.datx')
C = f'{NoR_WD}C.datx'

#CALC B
mx.load_data(AB)
mx.subtract_data(A)
mx.save_data(f'{NoR_WD}B_RF.datx')
B_RF = f'{NoR_WD}B_RF.datx'
mx.flip_data()
mx.save_data(f'{NoR_WD}B.datx')
B = f'{NoR_WD}B.datx'

#CAL CHECK

mx.load_data(BC_R5)
mx.subtract_data(B)
mx.subtract_data(C)
mx.save_data(f'{NoR_WD}Diff.datx')

#Notify of completion
ui.show_dialog("Analysis is complete.", ui.DialogMode.message_ok, message_font=Font)
