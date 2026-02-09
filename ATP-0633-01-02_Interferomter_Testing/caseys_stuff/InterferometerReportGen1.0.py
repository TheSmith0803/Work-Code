# Interferometer Report Generator 
# Made by Casey Provitera 2025 

from zygo.core import *
from zygo import masks
from zygo import mx, ui
from zygo import instrument
from zygo.units import Units
from zygo import slices
import zygo.connectionmanager as cm
import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
import os
import csv
import shutil 
import subprocess
import time

cm.connect()

# For this script the window class drives everything
class Window:
    """
    Represents a window for generating objective reports.

    Attributes: 
        variables, string and float, which tell us information about if tests passed or not
        functions which calculate or retreieve those values 
    """
    RemoteFuncVal = str()
    CollimateVerifyVal = str()
    BeamAt = str()
    SatCenter = str()
    ArtifactPass = str()
    xCent = float()
    yCent = float()
    Diam = float()
    HotSpotPV = float()
    LL5percent = float()
    LL10percent = float()
    LL100percent = float()
    SphereDiff = float()
    LaserPow = float()
    LeakCurr = float()
    GroundBound = float()
    IRDS = float()
    cameraFOVx = int()
    cameraFOVy = int()
    cMin = int()
    cMax = int()
    repeat = str()
    itf = str()
    SN = str()
    text_fields = []
    SN_field = []
    font = 'Comic Sans MS'
    fontSize = 11
    buttonColor = ["#7C7C7C", '#00FA9A', '#DC3220']
    SavedDataPath = str()
    timeUsed = str()
    alreadyDone = []
    path = str()

    simplepass = float()
    rmsmean = float()
    rms2sigma = float()
    pixelpass = float()
    simplepassBounds = float()
    wavefrontpassBounds = float()
    pixelpassBounds = float()
    repeatPass = bool()
    email = str()
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.geometry("900x500") # WxH
        self.root.title("Interferometer Report Generator")
        self.addbuttons = True
        
        # Initialize the test buttons
        self.initStartButton()

        # Initialize text fields for user input
        self.init_text_fields()
        
        self.root.mainloop()
    
    # getting the values from the text fields 
    def retrieve_input(self):
        """Retrieves user input from text fields."""
        return tuple(field.get("1.0", "end-1c") for field in self.text_fields)

    def init_text_fields(self):
        """Initializes text fields for user input."""
        labels = [
            "Operator Name (e.g., John Doe):",
            "PD Reference (e.g., PD123456):",
            "Customer Name (e.g., ZYGO Corp):"
        ]

        row=1
        for label in labels:
            lbl = tk.Label(self.root, text=label, font=(self.font, self.fontSize))
            lbl.grid(row=row, column=1, padx=2)
            text_field = tk.Text(self.root, height=1, width=25, font=(self.font, self.fontSize))
            text_field.grid(row=row, column=2, padx=2)
            self.text_fields.append(text_field)
            row+=1

    def quit(self):
        """Closes the Tkinter window."""
        self.root.destroy()

    def init_buttons(self):
        textList = ['REMOTE FUNCTIONS', 'COLLIMATION VERIFICATION', 'QUICK FRINGE ACQUISITION',
                    'IMAGE CENTER VERIFICATION', 'SYSTEM ARTIFACTS', 'COLLIMATOR HOT SPOT CHECK',
                    'SYSTEM LIGHT OUTPUT', 'CAMERA SHUTTER CHECK', 'ITF TEST', 'RMS DIFFERENCE/SPHERE TEST - MX',
                    'BEAM ATTENUATOR', 'LASER POWER OUTPUT', 'REPEATABILITY \nPSI & QPSI DATA ACQUISITION',
                    'HIGH VOLTAGE TEST']
        
        # defining all the buttons
        # i had had it in a nice loop but to change the color we need to define them all individually 
        button1 = tk.Button(self.root, text=textList[0], command=lambda : [self.RemoteFunc(), self.changeColor(button1, self.RemoteFuncVal=='True')], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button1.grid(row=10, column=1, padx=5, pady=5)
        button2 = tk.Button(self.root, text=textList[1], command=lambda : [self.CollimateVerify(), self.changeColor(button2, self.CollimateVerifyVal=='True')], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button2.grid(row=10, column=2, padx=5, pady=5)
        button3 = tk.Button(self.root, text=textList[2], command=lambda : [self.QuickFringe(), self.changeColor(button3, True)], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button3.grid(row=10, column=3, padx=5, pady=5)

        button4 = tk.Button(self.root, text=textList[3], command=lambda : [self.ImageCentVerify(), self.changeColor(button4, (float(self.xCent)<self.cMax and float(self.xCent)>self.cMin and float(self.yCent)<self.cMax and float(self.yCent)>self.cMin))], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button4.grid(row=11, column=1, padx=5, pady=5)
        button5 = tk.Button(self.root, text=textList[4], command=lambda : [self.SysArtificats(), self.changeColor(button5, (self.ArtifactPass=='True'))], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button5.grid(row=11, column=2, padx=5, pady=5)
        button6 = tk.Button(self.root, text=textList[5], command=lambda : [self.CollimateHotSpot(), self.changeColor(button6, (float(self.HotSpotPV)<25))], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button6.grid(row=11, column=3, padx=5, pady=5)

        button7 = tk.Button(self.root, text=textList[6], command=lambda : [self.SysLightOut(), self.changeColor(button7, self.SatCenter=='True')], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button7.grid(row=12, column=1, padx=5, pady=5)
        button8 = tk.Button(self.root, text=textList[7], command=lambda : [self.CamShutter(), self.changeColor(button8, True)], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button8.grid(row=12, column=2, padx=5, pady=5)
        button14 = tk.Button(self.root, text=textList[8], command=lambda : [self.ITF(), self.changeColor(button14, self.itf == 'True')], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button14.grid(row=12, column=3, padx=5, pady=5)

        button9 = tk.Button(self.root, text=textList[9], command=lambda : [self.RMSDiffSphere(), self.changeColor(button9, (float(self.SphereDiff)<4))], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button9.grid(row=13, column=1, padx=5, pady=5)
        button10 = tk.Button(self.root, text=textList[10], command=lambda : [self.BeamAtten(), self.changeColor(button10, self.BeamAt=='True')], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button10.grid(row=13, column=2, padx=5, pady=5)
        button11 = tk.Button(self.root, text=textList[11], command=lambda : [self.LaserPowOut(), self.changeColor(button11, (float(self.LaserPow)<1))], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button11.grid(row=13, column=3, padx=5, pady=5)
        
        button12 = tk.Button(self.root, text=textList[12], command=lambda : [self.Repeatable(), self.changeColor(button12, self.repeatPass)], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button12.grid(row=14, column=1, padx=5, pady=5)
        button13 = tk.Button(self.root, text=textList[13], command=lambda : [self.HighVoltage(), self.changeColor(button13, (float(self.GroundBound)<1 and float(self.LeakCurr)<1 and float(self.IRDS)>100))], bg=self.buttonColor[0], font=(self.font, self.fontSize))
        button13.grid(row=14, column=2, padx=5, pady=5)
        
        button15 = tk.Button(self.root) # holder variable to store the SN in the CSV (fake button)
        button16 = tk.Button(self.root) # holder variable to store the EMAIL fake button

        buttonDict = {'RemoteFunc':button1, 'CollimateVerify':button2, 'QuickFringe':button3, 
                      'ImageCentVerify':button4, 'SysArtificats':button5, 'CollimateHotSpot':button6,
                      'SysLightOut':button7, 'CamShutter':button8, 'RMSDiffSphere':button9,
                      'BeamAtten':button10, 'LaserPowOut':button11, 'Repeatable':button12, 'HighVoltage':button13, 
                      'ITF':button14, 'Serial Made':button15, 'email':button16}
        
        checkDict = {'RemoteFunc':(self.RemoteFuncVal=='True'), 'CollimateVerify':(self.CollimateVerifyVal=='True'), 'QuickFringe':True, 
                      'ImageCentVerify':(float(self.xCent)<self.cMax and float(self.xCent)>self.cMin and float(self.yCent)<self.cMax and float(self.yCent)>self.cMin), 
                      'SysArtificats':(self.ArtifactPass=='True'), 'CollimateHotSpot':(float(self.HotSpotPV)<25),
                      'SysLightOut':(self.SatCenter=='True'), 'CamShutter':True, 'RMSDiffSphere':(float(self.SphereDiff)<4),
                      'BeamAtten':(self.BeamAt=='True'), 'LaserPowOut':(float(self.LaserPow)<1), 'Repeatable':self.repeat=='True', 
                      'HighVoltage':(float(self.GroundBound)<1 and float(self.LeakCurr)<1 and float(self.IRDS)>100), 
                      'ITF':True, 'Serial Made':True, 'email':True}
        
        for button in self.alreadyDone:
            self.changeColor(buttonDict[button], checkDict[button])

        self.GenButton = tk.Button(self.root, text="Generate Report", command=self.GenReport, font=(self.font, self.fontSize))
        self.GenButton.grid(row=10+5, column=2, padx=5, pady=5)
    
    def changeColor(self, button, check):
        # changes the color of the buttons after they have been pressed
        # based on the passing criteria of each button 
        if check:
            button.config(bg=self.buttonColor[1])
        else:
            button.config(bg=self.buttonColor[2])
    
    def initStartButton(self):
        # the user will fill in the 4 text boxes then hit start, 
        # which will then open up the second screen which has all the ATP test buttons
        self.z = tk.Button(self.root, text="Start", font=(self.font, self.fontSize), command=self.set_path)
        self.z.grid(row=6,column=1,padx=5, pady=20)
        
    def settingsFilesCheck(self):
        # checking if all files exist
        
        # might need to change in the future to make it work with any system
        needToHave = ['QF_Default.setx','QF_Illumination.setx','LightOutput.masx', 'QF_CameraCentration.setx',
                      'QF_Shutter_5pct.setx','QF_Shutter_10pct.setx','QF_Shutter_100pct.setx',]
        
        files = os.listdir(self.path + r'\\Settings Files')
        for needed in needToHave:
            if needed in files: pass
            else:
                root = tk.Tk()
                root.withdraw()
                file = filedialog.askopenfilename(title=f'Missing {needed} file') # asks user where each missing settings file is
                # change path do not move files
                shutil.copy(file, self.path+r'\\Settings Files')
                root.destroy() 

    def set_path(self):
        # tells us if we have the CSV or not yet
        self.path = filedialog.askdirectory(title="Select Data Folder")

        dataAvalible = self.checkForData()

        if not dataAvalible:
            lbl = tk.Label(self.root, text = 'Machine Serial Number', font=(self.font, self.fontSize))
            lbl.grid(row=1, column=3, padx=2)
            snf = tk.Text(self.root, height=1, width=25, font=(self.font, self.fontSize))
            snf.grid(row=2, column=3, padx=2)
            self.SN_field.append(snf)

            # make a button to submit the SN
            submit = tk.Button(self.root, text="Submit SN", command=self.getSN, font=(self.font, self.fontSize))
            submit.grid(row = 3, column = 3, padx=5, pady=5)
            
        else:
            lbl = tk.Label(self.root, text = 'Machine Serial Number', font=(self.font, self.fontSize))
            lbl.grid(row=1, column=3, padx=2)
            lbl = tk.Label(self.root, text = self.SN, font=(self.font, self.fontSize))
            lbl.grid(row=2, column=3, padx=2)
            self.startMain()

    def getSN(self):
        trueSN = instrument.get_system_serial_number()
        self.SN = tuple(field.get("1.0", "end-1c") for field in self.SN_field)[0] # this is getting the text out of the text field in the tkinter window
        if self.SN==trueSN:
            self.clearCSV('Serial Made', [self.SN])
            self.startMain()
        else:
            # we want to tell the user the SN is invalid 
            popup('Serial Number off', 'Enter a Serial number\n That matches the serial number of the machine.')

    def startMain(self):
        if (self.addbuttons):
            self.addbuttons = False
            set = os.listdir(self.path)
            if 'Settings Files' in set:
                # we know we have the Settings Files
                self.settingsFilesCheck() 
            else:
                # we create the Settings Files folder 
                os.mkdir(self.path + r'\\Settings Files')
                self.settingsFilesCheck()
            key = self.SN[-6:-4]
            options = {'12':640, '24':1240, '36':612, '33':1696} # gets rid of match case statement
            # key for 1.2 = 12
            # key for 2.4 = 24
            # key for 1.2+ = 36
            # key for 3.3 = 33

            # sets limits for camera centration test 
            if key in options.keys(): # these values are used to determine if the camera is centered
                self.cameraFOVx = self.cameraFOVy = options[key]*2
                self.cMin = options[key]-5
                self.cMax = options[key]+5
            else: # defualt case is an incoherant
                # key for ICO = 10
                defualt = 600
                self.cameraFOVx = self.cameraFOVy = defualt*2
                self.cMin = defualt-5
                self.cMax = defualt+5

            self.getEmail()

            self.init_buttons()
            # this might need to be changed at some point
            # add the custom workspace to the actual form manufacturing application
            app = fr"\\midfile01\\Departments\\Metrology MFG\\Casey Provitera\\ATP Report\\InterferometerReport.appx"
            mx.open_application(app)
        else:
            return
    
    def getEmail(self):
        self.email = fillVal('email')
        self.clearCSV('email',[self.email])
    
    def checkForData(self):
        # function is used to see if the program was cut short
        # if it was we read from a csv file that has saved the data of a previous run
        # from that file we know what funcitons were run and the values of the variables they collected
        self.SavedDataPath = self.path + r'\\SavedData.csv'
        self.timeUsed = self.path + r'\\timeUsed.csv'
        toreturn = False
        if(os.path.isfile(self.SavedDataPath)):
            toFill = {'RemoteFunc':self.RemoteFuncVal, 'CollimateVerify':self.CollimateVerifyVal, 
                      'SysArtificats':self.ArtifactPass, 'CollimateHotSpot':self.HotSpotPV,
                      'SysLightOut':self.SatCenter, 'RMSDiffSphere':self.SphereDiff,
                      'BeamAtten':self.BeamAt, 'LaserPowOut':self.LaserPow, 'Serial Made':self.SN, 'ITF':self.ITF}
            with open(self.SavedDataPath, 'r') as oldfile:
                reader = csv.DictReader(oldfile)
                for row in reader:
                    # this is the list that tells us what functions were already run, it is used to change the button colors
                    self.alreadyDone.append(row['Function Name'])
                    toFill[row['Function Name']] = row['Saved Value 1']
                    if row['Function Name'] == 'ImageCentVerify': 
                        self.xCent= row['Saved Value 1']
                        self.yCent= row['Saved Value 2']
                    elif row['Function Name'] == 'CamShutter': 
                        self.LL5percent= row['Saved Value 1']
                        self.LL10percent= row['Saved Value 2']
                        self.LL100percent= row['Saved Value 3']
                    elif row['Function Name'] == 'HighVoltage': 
                        self.LeakCurr= row['Saved Value 1']
                        self.GroundBound= row['Saved Value 2']
                        self.IRDS= row['Saved Value 3']
                    elif row['Function Name'] == 'Repeatable':
                        self.simplepass = row['Saved Value 1']
                        self.rmsmean = row['Saved Value 2'] 
                        self.rms2sigma =  row['Saved Value 3']
                        self.pixelpass = row['Saved Value 4']

            # if statements to set the varables to data that had been previously collected 
            for func in self.alreadyDone:
                if func == 'RemoteFunc': self.RemoteFuncVal = toFill[func]
                elif func == 'CollimateVerify': self.CollimateVerifyVal = toFill[func]
                elif func == 'SysArtificats': self.ArtifactPass = toFill[func]
                elif func == 'CollimateHotSpot': self.HotSpotPV = toFill[func]
                elif func == 'SysLightOut': self.SatCenter = toFill[func]
                elif func == 'RMSDiffSphere': self.SphereDiff = toFill[func]
                elif func == 'BeamAtten': self.BeamAt = toFill[func]
                elif func == 'LaserPowOut': self.LaserPow = toFill[func]
                elif func == 'ITF' : self.itf = toFill[func]
                elif func == 'email' : self.email = toFill[func]
                elif func == 'Serial Made' : 
                    self.SN = toFill[func]
                    if self.SN == instrument.get_system_serial_number(): 
                        toreturn = True
        else:
            with open(self.SavedDataPath, 'x', newline='') as newFile:
                writer = csv.writer(newFile)
                writer.writerow(('Function Name', 'Saved Value 1', 'Saved Value 2', 'Saved Value 3', 'Saved Value 4'))
            with open(self.timeUsed, 'x', newline='') as timeF:
                writer = csv.writer(timeF)
                writer.writerow(('Function Name', 'Time in seconds to run'))
        return toreturn

    # functions for each button
    def RemoteFunc(self):
        start = time.time()
        # boolean that says if remote functions work 
        mx.load_settings(self.path+r'\\Settings Files\\QF_Default.setx')
        
        # starting the remote computer app
        os.startfile(r"C:\\Program Files\\Zygo\\Mx\\Utilities\\Wand\\RemoteTst.exe")

        popup('Remote Function Test', 'Follow remote function test procedure.')
        question = 'Do the remote functions work?'
        self.RemoteFuncVal = str(YesorNo(question).get())
        self.clearCSV('RemoteFunc', [self.RemoteFuncVal])
        end = time.time()
        print('REMOTE FUNCTIONS Complete.')
        popup('RemoteFunc Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('RemoteFunc', (end-start))
        
    def CollimateVerify(self):
        start = time.time()
        popup('Reference Plate', 'Set up a reference plate in front of the system.')
        # boolean that says if Collimator verify work 
        question = 'Are the fringes parrallel to the \n reference on the sheer plate?'
        self.CollimateVerifyVal = str(YesorNo(question).get())
        self.clearCSV('CollimateVerify', [self.CollimateVerifyVal])
        end = time.time()
        print('COLLIMATION VERIFICATION Complete.')
        popup('CollimateVerify Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('CollimateVerify', (end-start))

    def QuickFringe(self):
        start = time.time()
        popup('Quick Fringe Tests', 'Complete manual quick fringe step \nin ATP before clicking next.')
        ui.get_tab("Measurement").get_group("Measurement").get_container("Surface").show()
        ui.print(ui.PrintMode.Workspace, self.path + r"\\Manufacturing ATP\\Reports\\QuickFringe.pdf")
        self.clearCSV('QuickFringe', [True])
        end = time.time()
        print('QUICK FRINGE ACQUISITION Complete.')
        popup('QuickFringe Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('QuickFringe', (end-start))
    
    def ImageCentVerify(self):
        start = time.time()
        # new way loads a settings file measures and pulls values much faster
        popup('Image Center Tests', 'Make sure there is NO cavity, the laser \n should NOT be measuring anything.')

        mx.load_settings(self.path+r'\\Settings Files\\QF_CameraCentration.setx')
        # need to make sure measurement mode is in intensity this should be taken care of by the settings file
        # want to drive shutter speed to 100%
        shutPath = "Instrument", "Measurement Setup", "Shutter Speed"
        mx.set_control_number(shutPath,100,Units.Percent)
        instrument.auto_light_level()
        instrument.measure()
        # this path only shows up after measuring
        self.xCent = mx.get_result_number(('Analysis', 'Intensity Data Processing', 'Analyze Result (1)', 'Surface', 'Spatial Parameters', 'Centroid', 'Centroid X'), unit= Units.Pixels)
        self.yCent = mx.get_result_number(('Analysis', 'Intensity Data Processing', 'Analyze Result (1)', 'Surface', 'Spatial Parameters', 'Centroid', 'Centroid Y'), unit= Units.Pixels)
        self.clearCSV('ImageCentVerify', [self.xCent, self.yCent])

        xgood = float(self.xCent)<self.cMax and float(self.xCent)>self.cMin
        ygood = float(self.yCent)<self.cMax and float(self.yCent)>self.cMin
        end = time.time()
        if xgood and ygood:
            popup('Center', f'Both X center - {self.xCent:.2f}\nor Y center - {self.yCent:.2f} \nare inbetween {self.cMin} and {self.cMax}.')
        elif xgood and not ygood:
            popup('Center', f' Y center - {self.yCent:.2f}\nis not inbetween \n{self.cMin} and {self.cMax}')
        elif not xgood and ygood:
            popup('Center', f'X center - {self.xCent:.2f}\nis not inbetween \n{self.cMin} and {self.cMax}')
        elif not xgood and not ygood:
            popup('Center', f'Neither X center - {self.xCent:.2f}\nor Y center - {self.yCent:.2f} \nare inbetween {self.cMin} and {self.cMax}.')

        mx.save_data(self.path + fr"\\Manufacturing ATP\\Camera Centration\\{self.SN}_Camera Centration.datx")
        ui.print(ui.PrintMode.Workspace, self.path + fr"\\Manufacturing ATP\\Camera Centration\\{self.SN}_Camera Centration.png")

        print('IMAGE CENTER VERIFICATION Complete.')
        
        popup('ImageCentVerify Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('ImageCentVerify', (end-start))
        
    def SysArtificats(self):
        start = time.time()
        # pull pv and mean value for each slice and calculate needed value
        popup('Artifacts Tests', 'Make sure there is NOT a cavity, the laser \n should NOT be measuring anything.')
        mx.load_settings(self.path+r'\\Settings Files\\QF_Illumination.setx')
        
        instrument.measure()
        # gives the user a bigger space to see the artifacts and slices
        ui.get_tab("Analysis").get_group("Intensity").get_container("Intensity").show()
        popup('Artifacts Tests', 'Create the artifact slices on \n the intensity measurement.')

        # this will give a screen shot of the artifacts for linear and 1 for radial
        popup('Artifacts Tests', 'Please have the radial artifacts selected.')
        ui.print(ui.PrintMode.Workspace, self.path + r"\\Manufacturing ATP\\Artifact Check\\RadialArtifacts.png")

        popup('Artifacts Tests', 'Please have the linear artifacts selected.')
        ui.print(ui.PrintMode.Workspace, self.path + r"\\Manufacturing ATP\\Artifact Check\\LinearArtifacts.png")
        
        conPath = ("Analysis", "Intensity", "Intensity", "Intensity")
        controlLocation = ui.get_control(conPath)
        # going to use these to know how many slices only need the len of each
        linArt = slices.get_all_linear_slices(controlLocation) 
        radArt = slices.get_all_radial_slices(controlLocation) 
        LinSliceNum = len(linArt)
        RadSliceNum = len(radArt)

        mx.save_data(self.path + r'\\Manufacturing ATP\\Artifact Check\\' + self.SN[-7:] + r'_Artifact.datx')
        mx.save_settings(self.path + r'\\Manufacturing ATP\\Artifact Check\\' + self.SN[-7:] + r'_Load_Artifact.setx')
        
        # the three values we need are PV for both Radial and linear, mean fro radial, and peak for linear
        # radial PV/2mean needs to be less than 5 to pass
        # linear PV/Peak needs to be less than 30 to pass

        linDropOff = []
        radContrast = []
        toreturn = True
        failedArt = ''
        passedArt = ''

        # for what ever reason the numbers are stored as strings in mx so I need to convert them to numbers 
        for i in range(RadSliceNum):
            pv = mx.get_result_string(("Analysis", "Slices", "Intensity (2)", "Radial Slices", f"Slice {i+1}", "Profile Parameters", "Height Parameters", "PV"))
            mean = mx.get_result_string(("Analysis", "Slices", "Intensity (2)", "Radial Slices", f"Slice {i+1}", "Profile Parameters", "Height Parameters", "Mean"))
            # pv and mean are current strings with 'Counts' at the end need to make them floats 
            pv = float(pv.split(' ')[0])
            mean = float(mean.split(' ')[0])
            decimal = pv/(2*mean)

            radContrast.append(decimal) 
            if (decimal >= .05):
                toreturn = False
                failedArt += f'\nRadial Slice {i+1}: {(100*decimal):.2f}% not < 5%.'
            else:
                passedArt += f'\nRadial Slice {i+1}: {(100*decimal):.2f}% < 5%.'

        for i in range(LinSliceNum):
            pv = mx.get_result_string(("Analysis", "Slices", "Intensity (2)", "Linear Slices", f"Slice {i+1}", "Profile Parameters", "Height Parameters", "PV"))
            peak = mx.get_result_string(("Analysis", "Slices", "Intensity (2)", "Linear Slices", f"Slice {i+1}", "Profile Parameters", "Height Parameters", "Peak"))
            # pv and mean are current strings with 'Counts' at the end need to make them floats 
            pv = float(pv.split(' ')[0])
            peak = float(peak.split(' ')[0])
            decimal = pv/peak

            linDropOff.append(decimal) 
            if (decimal >= .30):
                toreturn = False
                failedArt += f'\nLinear Slice {i+1}: {(100*decimal):.2f}% not < 30%.'
            else:
                passedArt += f'\nLinear Slice {i+1}: {(100*decimal):.2f}% < 30%.'
        
        self.ArtifactPass = str(toreturn)
        self.clearCSV('SysArtificats', [self.ArtifactPass])
        end = time.time()
        if toreturn:
            popup('Pass', f'All artifacts pass: \n{passedArt}')
        else:
            popup('Fail', f'The following artifacts fail,\n {failedArt}')
        print('SYSTEM ARTIFACTS Complete.')
        popup('SysArtificats Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        ui.get_tab("Measurement").get_group("Measurement").get_container("Surface").show()
        self.storetime('SysArtificats', (end-start))
        
    def CollimateHotSpot(self):
        start = time.time()
        measure_mode = ("Instrument", "Measurement Setup", "Measure Mode")
        mx.set_control_string(measure_mode, "PSI")
        instrument.auto_light_level()
        popup('Colimator Hotspot Test', 'Make sure you have a cavity and can \n see fringes on the live display.')
        mx.load_settings(self.path+r'\\Settings Files\\QF_Default.setx')
        ui.get_tab("Measurement").get_group("Measurement").get_container("Surface").show()
        all_masks = masks.Masks()
        maskpath = self.path + r"\\Settings Files\\LightOutput.masx"
        all_masks.load(filename = maskpath)
        mask = masks.Masks()
        for m in mask:
            m.resize(self.cameraFOVx*0.1,self.cameraFOVy*0.1)
            m.move_absolute(self.cameraFOVx/2,self.cameraFOVy/2)
        
        instrument.measure()  
        self.HotSpotPV = mx.get_result_number(("Analysis", "Surface", "PV"), unit=Units.NanoMeters)
        self.clearCSV('CollimateHotSpot', [self.HotSpotPV])
        if (float(self.HotSpotPV)<25):
            popup('Pass', f'Hot spot PV = {self.HotSpotPV:.3f} and is <25nm.')
        else:
            popup('Fail', f'Hot spot PV = {self.HotSpotPV:.3f} and is not <25nm.')
        mx.save_data(self.path + r'\\Manufacturing ATP\\' + self.SN[-7:] +r'Hotspot.datx')
        end = time.time()
        print('COLLIMATOR HOT SPOT CHECK Complete.')
        popup('CollimateHotSpot Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('CollimateHotSpot', (end-start))
                        
    def SysLightOut(self):
        start = time.time()
        ui.get_tab("Measurement").get_group("Measurement").get_container("Surface").show()
        all_masks = masks.Masks()
        maskpath = self.path + r"\\Settings Files\\LightOutput.masx"
        all_masks.load(filename = maskpath)
        # performs mask adjustment for all masks. This is cause I don't know how to select a specific mask. 
        # works since we only use one mask
        mask = masks.Masks()
        for m in mask:
            m.resize(self.cameraFOVx*0.4,self.cameraFOVy*0.4)
            m.move_absolute(self.cameraFOVx/2,self.cameraFOVy/2)

        # technician now needs to manually satuarat the light level
        # make it say something about if the system is incoherant
        popup('System Light output Tests', "If the system is an Incoherent \ncreate a cavity with many fringes, \notherwise do not have a cavity. \nIncrease the light level to \nsaturate only the middle of the image.")

        # boolean that says if hot spot is centered
        question = 'Is the middle of the Saturated zone in the mask?'
        self.SatCenter = str(YesorNo(question).get())
        self.clearCSV('SysLightOut', [self.SatCenter])
        # screenshot of intensity hotspot
        ui.get_tab("Measurement").get_group("Measurement").get_container("Surface").show()
        # to be saved with the last 7 digits of the serial number in the file name
        ui.print(ui.PrintMode.Workspace, self.path + fr"\\Manufacturing ATP\\System Light Output\\{self.SN[-7:]}_LightOutput.pdf")
        end = time.time()        
        print('SYSTEM LIGHT OUTPUT Complete.')
        popup('SysLightOut Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('SysLightOut', (end-start))
 
    def CamShutter(self):
        start = time.time()
        measure_mode = ("Instrument", "Measurement Setup", "Measure Mode")
        mx.set_control_string(measure_mode, "PSI")
        instrument.auto_light_level()
        popup('Camera Shutter Test', 'Make sure you have a cavity and can \n see fringes on the live display.')
        # old camera shutter script being added in here 
            # i changed it a bit
        settingspath = self.path + r"\\Settings Files\\"
        savepath = self.path + r"\\Manufacturing ATP\\Camera Shutter Check"
        settingsfiles = {
        "5pct":"\\QF_Shutter_5pct.setx",
        "10pct":"\\QF_Shutter_10pct.setx",
        "100pct":"\\QF_Shutter_100pct.setx"
        }

        lightLevels = []
        for key, value in settingsfiles.items():
            mx.load_settings(settingspath + value)
            instrument.measure()
            mx.save_data(savepath + r"\\" + self.SN[-7:] + r"Shutter" + key + ".datx")
            ui.get_tab("Measurement").get_group("Measurement").get_container("Surface").show()
            gridpath = ("Instrument", "Measurement Setup", "Light Level")
            lightlevel = mx.get_attribute_number(gridpath, Units.Percent)
            lightLevels.append(lightlevel)
        self.LL5percent, self.LL10percent, self.LL100percent = lightLevels[0], lightLevels[1], lightLevels[2]
        self.clearCSV('CamShutter', [self.LL5percent, self.LL10percent, self.LL100percent])
        end = time.time()
        print('CAMERA SHUTTER CHECK Compelte.')
        popup('CamShutter Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('CamShutter', (end-start))
        
    def RMSDiffSphere(self):
        start = time.time()
        measure_mode = ("Instrument", "Measurement Setup", "Measure Mode")
        mx.set_control_string(measure_mode, "PSI")
        instrument.auto_light_level()

        popup('Sphere Difference Tests', 'Make sure you are out of cats eye\nand can see fringes once TF has\nbeen critically aligned using cats eye.')

        subprocess.run(['python', fr'{self.path}\\Settings Files\\Scripts\\Sphere Difference Test.py'])

        # we should not need to load a file anymore since it is already loaded 
        ui.get_tab("Measurement").get_group("Measurement").get_container("Surface").show()
        gridpath = ("Analysis", "Surface", "RMS")
        SDiffRMS = mx.get_result_number(gridpath, Units.NanoMeters)
        self.SphereDiff = SDiffRMS
        self.clearCSV('RMSDiffSphere', [self.SphereDiff])
        end = time.time()
        if (float(self.SphereDiff)<4):
            popup('Sphere Diff Pass', f'Sphere Difference RMS = {self.SphereDiff:.3f} and is <4nm.')
        else:
            popup('Sphere Diff Fail', f'Sphere Difference RMS = {self.SphereDiff:.3f} and is not <4nm.')

        print('RMS DIFFERENCE/SPHERE TEST - MX Complete.')
        popup('RMSDiffSphere Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('RMSDiffSphere', (end-start))

    def BeamAtten(self):
        start = time.time()
        # boolean that says if BEAM ATTENUATOR is safe 
        question = 'Is the Beam Attenuator working and in place?'
        self.BeamAt = str(YesorNo(question).get())
        self.clearCSV('BeamAtten', [self.BeamAt])
        end = time.time()
        print('BEAM ATTENUATOR Complete.')
        popup('Beam Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('BeamAtten', (end-start))

    def LaserPowOut(self):
        start = time.time()
        instrument.set_light_level(100)
        popup('Laser Power Output Test', 'Carefully place the 7mm detector \n inside the accessory receptacle.')

        self.LaserPow = fillVal('Laser power (mW) \n<1 to pass')
        self.clearCSV('LaserPowOut', [self.LaserPow])
        print('LASER POWER OUTPUT Complete')
        instrument.auto_light_level()
        end = time.time()
        popup('Laser Power Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('LaserPowOut', (end-start))

    def HighVoltage(self):
        start = time.time()
        # array that has the high voltage numbers
        textvals = ['High Voltage Values', 'Leakage Current (mA) \n<1 to pass', 'Ground Bound (m Ohms) \n<1 to pass', 'Insulation Resistance (M Ohms) \n>100 to pass']
        HighV = fillVals(textvals)
        # Current, ground bound, Insulation Resistance and Dielectric Strength
        self.LeakCurr, self.GroundBound, self.IRDS = HighV[0], HighV[1], HighV[2]
        self.clearCSV('HighVoltage', [self.LeakCurr, self.GroundBound, self.IRDS])
        print('HIGH VOLTAGE TEST Complete')
        end = time.time()
        popup('HighVoltage Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('HighVoltage', (end-start))

    def Repeatable(self):
        start = time.time()
        popup('Repeatability Test', 'Complete the manual Repeatbility \nsteps before hitting next.')
        subprocess.run(['python', fr'{self.path}\\Settings Files\\Scripts\\Repeatability Script.py'])
        end = time.time() # different spot than the rest becuae user will walk away and probably wont be here for the exact ending moment

        """ #################### WHERE TO PUT THE EMAIL #################### """
        rewrite = []
        with open(self.SavedDataPath, 'r') as file:
            reader = csv.reader(file)
            for row in reader:
                rewrite.append(row)
        for row in rewrite:
            if row[0] == 'Repeatable':
                self.simplepass = float(row[1])
                self.rmsmean = float(row[2]) 
                self.rms2sigma = float(row[3])
                self.pixelpass = float(row[4])
                
        twosigrmspath = ("Instrument", "Wavefront Test", "2σ RMS Simple Repeatability")
        meanrmspath = ("Instrument", "Wavefront Test", "Mean RMS Wavefront Repeatability") 
        twosigmwavefront = ("Instrument", "Wavefront Test", "2σ RMS Wavefront Repeatability")
        ninetyninepointfive = ("Instrument", "Wavefront Test", "99.5% Peak Pixel Deviation")

        self.simplepassBounds = float(mx.get_control_number(twosigrmspath, Units.NanoMeters)) # getting control numbers gives strings not floats
        self.wavefrontpassBounds = float(mx.get_control_number(twosigmwavefront, Units.NanoMeters))+ float(mx.get_control_number(meanrmspath, Units.NanoMeters)) # only sum needs to be check not individual parts
        self.pixelpassBounds = float(mx.get_control_number(ninetyninepointfive, Units.NanoMeters))
        
        self.repeatPass = False 
        # make sure that these are all numbers 
        if self.simplepass <= self.simplepassBounds and (self.rmsmean+self.rms2sigma) <= self.wavefrontpassBounds and self.pixelpass <= self.pixelpassBounds:
            self.repeatPass = True

        print('REPEATABILITY ACQUISITION Complete')

        #This includes how long the system was waiting for the user to press ok the number previously shown is the true measure of time taken
        popup('Repeatable Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.\nThis time includes the time \nthat the system was left waiting.')
        self.storetime('Repeatable', (end-start))

    def ITF(self):
        start = time.time()
        #call itf script without coping and pasting all the code into here 
        popup('ITF Test', 'Complete the ITF steps manually before hitting next.')
        for file in os.listdir(fr'{self.path}\\Settings Files\\Scripts'):
            if file.startswith('ITF'):
                subprocess.run(['python', fr'{self.path}\\Settings Files\\Scripts\\{file}'])
        self.itf = str(YesorNo('Did the ITF test pass').get())
        self.clearCSV('ITF', [self.itf=='True'])
        print('ITF TEST Complete')
        end = time.time()
        popup('ITF Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')
        self.storetime('ITF', (end-start))

    def clearCSV(self, givenFunc, newVals:list):
        # this will be used to update the csv file whenever we try to wrte to it 
        rewrite = []
        # read data
        with open(self.SavedDataPath, 'r') as file:
            reader = csv.reader(file)
            for row in reader:
                rewrite.append(row)

        # changed data 
        changed = False 
        for rows in rewrite:
            if givenFunc in rows[0]:
                for val in range(len(newVals)):
                    rows[val+1] = newVals[val]
                changed = True
        if not changed:
            rewrite.append([givenFunc, *newVals])
        
        # write data
        with open(self.SavedDataPath, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerows(rewrite)
    
    def storetime(self, givenFunc, time): # same logic as clear csv just for time data 
        rewrite = []
        with open(self.timeUsed, 'r') as file:
            reader = csv.reader(file)
            for row in reader:
                rewrite.append(row)

        changed = False
        for rows in rewrite:
            if givenFunc in rows[0]:
                rows[1] = time
                changed = True
        if not changed:
            rewrite.append([givenFunc, time])
            
        with open(self.timeUsed, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerows(rewrite)

    def GenReport(self):
        # it will gnerate the entire report for us from the data that was collected in the ATP
        ON, PDR, CN = self.retrieve_input()
        ui.get_tab("Analysis").get_group("Custom").get_container("Interferometer ATP Report").show()

        # define paths of where to put values gathered from ATP
        # going to be using mx.set_result_'TYPE OF RESULT'(path, value)
        # a lot of the paths are going to start with "Analysis", "Custom" since a lot of them are custum

        identify = self.SN[-6:-4]
        mx.clear_custom_result(("Analysis", "Custom", "Part Name"))
        options = {'36':'1.2k+','12':'1.2k','24':'2.4k','33':'3.3k'}
        if identify in options.keys():
            mx.set_result_string(("Analysis", "Custom", "Part Name"), options[identify])
        else:
            mx.set_result_string(("Analysis", "Custom", "Part Name"), 'ICO')
        
        strpaths = {
                self.SN:("Analysis", "Custom", "Serial Number"),
                ON:("Analysis", "Custom", "Operator Name"),
                PDR:("Analysis", "Custom", "PD Reference"),
                CN:("Analysis", "Custom", "Customer Name")
                }

        for key, value in strpaths.items():
            mx.clear_custom_result(value)
            mx.set_result_string(value, key)

        # remote function bool
        mx.clear_custom_result(("Analysis", "Custom", "Remote Functionallity"))
        mx.set_result_string(("Analysis", "Custom", "Remote Functionallity"), str(self.RemoteFuncVal))

        # collimator fringe parallel
        mx.clear_custom_result(("Analysis", "Custom", "Collimator Fringe Parallel"))
        mx.set_result_string(("Analysis", "Custom", "Collimator Fringe Parallel"), str(self.CollimateVerifyVal))

        # setting the x and y centers 
        mx.clear_custom_result(("Analysis", "Custom", "Center X"))
        mx.set_tolerance(("Analysis", "Custom", "Center X"), low=self.cMin, high=self.cMax)
        mx.set_result_number(("Analysis", "Custom", "Center X"), self.xCent)

        mx.clear_custom_result(("Analysis", "Custom", "Center Y"))
        mx.set_tolerance(("Analysis", "Custom", "Center Y"), low=self.cMin, high=self.cMax)
        mx.set_result_number(("Analysis", "Custom", "Center Y"), self.yCent)

        # for the artifacts we have a boolean value that tells us if all of them passed or if any one of them failed
        mx.clear_custom_result(("Analysis", "Custom", "Artifacts Pass"))
        mx.set_result_string(("Analysis", "Custom", "Artifacts Pass"), self.ArtifactPass)
        
        # setting the hot spot pv 
        mx.clear_custom_result(("Analysis", "Custom", "Collimator Hot Spot PV"))
        mx.set_tolerance(("Analysis", "Custom", "Collimator Hot Spot PV"), high=25, unit=Units.NanoMeters)
        mx.set_result_number(("Analysis", "Custom", "Collimator Hot Spot PV"), self.HotSpotPV, Units.NanoMeters)
        
        # setting saturation center boolean
        mx.clear_custom_result(("Analysis", "Custom", "Saturation Centered"))
        mx.set_result_string(("Analysis", "Custom", "Saturation Centered"), str(self.SatCenter))

        # settings light level percentage results
        mx.clear_custom_result(("Analysis", "Custom", "5% Shutter Speed Light Level Percent"))
        mx.clear_custom_result(("Analysis", "Custom", "10% Shutter Speed Light Level Percent"))
        mx.clear_custom_result(("Analysis", "Custom", "100% Shutter Speed Light Level Percent"))

        mx.set_result_number(("Analysis", "Custom", "5% Shutter Speed Light Level Percent"), self.LL5percent)
        mx.set_result_number(("Analysis", "Custom", "10% Shutter Speed Light Level Percent"), self.LL10percent)
        mx.set_result_number(("Analysis", "Custom", "100% Shutter Speed Light Level Percent"), self.LL100percent)

        # itf 
        mx.clear_custom_result(("Analysis", "Custom", "ITF Pass"))
        mx.set_result_string(("Analysis", "Custom", "ITF Pass"), str(self.itf))
        
        # setting rms SPhere difference 
        mx.clear_custom_result(("Analysis", "Custom", "RMS Sphere Difference"))
        mx.set_tolerance(("Analysis", "Custom", "RMS Sphere Difference"), high=4, unit=Units.NanoMeters)
        mx.set_result_number(("Analysis", "Custom", "RMS Sphere Difference"), self.SphereDiff, Units.NanoMeters)

        # setting beam boolean
        mx.clear_custom_result(("Analysis", "Custom", "Beam Attenuator in Place"))
        mx.set_result_string(("Analysis", "Custom", "Beam Attenuator in Place"), str(self.BeamAt))

        # repeatability 
        # needs to change to incoorperate the numbers we are saving 
        mx.clear_custom_result(("Analysis", "Custom", "RMS Simple Repeatability"))
        mx.clear_custom_result(("Analysis", "Custom", "RMS Wvf. Repeatability"))
        mx.clear_custom_result(("Analysis", "Custom", "Peak Pixel Deviation"))
        mx.set_tolerance(("Analysis", "Custom", "RMS Simple Repeatability"), high=self.simplepassBounds, unit=Units.NanoMeters)
        mx.set_tolerance(("Analysis", "Custom", "RMS Wvf. Repeatability"), high=self.wavefrontpassBounds, unit=Units.NanoMeters)
        mx.set_tolerance(("Analysis", "Custom", "Peak Pixel Deviation"), high=self.pixelpassBounds, unit=Units.NanoMeters)
        mx.set_result_number(("Analysis", "Custom", "RMS Simple Repeatability"), self.simplepass, Units.NanoMeters)
        mx.set_result_number(("Analysis", "Custom", "RMS Wvf. Repeatability"), (self.rmsmean+self.rms2sigma), Units.NanoMeters)
        mx.set_result_number(("Analysis", "Custom", "Peak Pixel Deviation"), self.pixelpass, Units.NanoMeters)

        # setting the laser power out 
        mx.clear_custom_result(("Analysis", "Custom", "Laser Power Output (mW)"))
        mx.set_tolerance(("Analysis", "Custom", "Laser Power Output (mW)"), high=1)
        mx.set_result_number(("Analysis", "Custom", "Laser Power Output (mW)"), self.LaserPow)

        # settings the high voltage test results 
        mx.clear_custom_result(("Analysis", "Custom", "Leakage Current (mA)"))
        mx.clear_custom_result(("Analysis", "Custom", "Ground Bound (m Ohms)"))
        mx.clear_custom_result(("Analysis", "Custom", "Insulation Resistance (M Ohms)"))

        mx.set_tolerance(("Analysis", "Custom", "Leakage Current (mA)"), high=1)
        mx.set_result_number(("Analysis", "Custom", "Leakage Current (mA)"), self.LeakCurr)
        mx.set_tolerance(("Analysis", "Custom", "Ground Bound (m Ohms)"), high=100)
        mx.set_result_number(("Analysis", "Custom", "Ground Bound (m Ohms)"), self.GroundBound)
        mx.set_tolerance(("Analysis", "Custom", "Insulation Resistance (M Ohms)"), low=100)
        mx.set_result_number(("Analysis", "Custom", "Insulation Resistance (M Ohms)"), self.IRDS)

        # putting artifact screen shot on final report
        imagepath = ("Analysis", "Custom", "Interferometer ATP Report", "Image")
        imgctrl = ui.get_control(imagepath)
        try:
            ui.set_image_grid(imgctrl, self.path + r"\\Manufacturing ATP\\Artifact Check\\RadialArtifacts.png")
        except Exception as e:
            print(f"Error loading Artifact Image: {e}")

        # mx will now tell us if the number is within the limits with colored boxes
        mx.analyze()
        ui.print(ui.PrintMode.Workspace, self.path + r"\\Manufacturing ATP\\Reports\\Report.pdf")

        result = ArchiveData(self.SN, self.path)
        popup('Finished', 'This completes the Interfereometer \nATP report generation script.')
        self.quit()
        
# my own helper functions
def YesorNo(question):
    # creates a Yes or No window where the user hits a button to set a boolean value
    YNwin = tk.Toplevel()
    YNwin.title('Yes or No')
    YNwin.geometry('350x200')
    label = tk.Label(YNwin, text=question+ '\nMust be YES to pass')
    label.pack(pady=5)
    toreturn = tk.BooleanVar()
    YES = tk.Button(YNwin, text='Yes', command=lambda:toreturn.set(True), font=(Window.font, Window.fontSize))
    NO = tk.Button(YNwin, text='No', command=lambda:toreturn.set(False), font=(Window.font, Window.fontSize))
    YES.pack(pady=5)
    NO.pack(pady=5)
    YES.wait_variable(toreturn)
    YNwin.destroy()
    return toreturn

def fillVal(value):
    # creates a window for the user to type in a value 
    fillWin = tk.Toplevel()
    toshow = f'Fill the {value} value'
    fillWin.title(toshow)
    fillWin.geometry('300x200')
    label = tk.Label(fillWin, text=toshow, font=(Window.font, Window.fontSize))
    label.pack(pady=5)
    txtField = tk.Text(fillWin, height=1, width=15)
    txtField.pack(pady=5)
    showChange = tk.BooleanVar()
    sendVal = tk.Button(fillWin, text='Submit', command=lambda:showChange.set(True), font=(Window.font, Window.fontSize))
    sendVal.pack(pady=5)
    txtField.wait_variable(showChange)
    toreturn = txtField.get('1.0', 'end-1c')
    fillWin.destroy()
    return toreturn

def fillVals(values):
    # creates a window fro the user to fill in 3 values
    fillWin = tk.Toplevel()
    toshow = f'Fill the {values[0]}'
    fillWin.title(toshow)
    fillWin.geometry('300x300')
    label = tk.Label(fillWin, text=toshow, font=(Window.font, Window.fontSize))
    label.pack(pady=5)
    label1 = tk.Label(fillWin, text=values[1])
    label1.pack(pady=5)
    txtField1 = tk.Text(fillWin, height=1, width=15)
    txtField1.pack(pady=5)
    label2 = tk.Label(fillWin, text=values[2])
    label2.pack(pady=5)
    txtField2 = tk.Text(fillWin, height=1, width=15)
    txtField2.pack(pady=5)
    label2 = tk.Label(fillWin, text=values[3])
    label2.pack(pady=5)
    txtField3 = tk.Text(fillWin, height=1, width=15)
    txtField3.pack(pady=5)
    showChange = tk.BooleanVar()
    sendVal = tk.Button(fillWin, text='Submit', command=lambda:showChange.set(True), font=(Window.font, Window.fontSize))
    sendVal.pack(pady=5)
    txtField3.wait_variable(showChange)
    toreturn = [txtField1.get('1.0', 'end-1c'), txtField2.get('1.0', 'end-1c'), txtField3.get('1.0', 'end-1c')]
    fillWin.destroy()
    return toreturn 

def popup(title, alert):
    popup = tk.Toplevel()
    popup.title(f'Warning, {title}')
    popup.geometry('450x350')
    label = tk.Label(popup, text=alert, font=(Window.font, Window.fontSize))
    label.pack(pady=5)
    toset = tk.BooleanVar()
    exit = tk.Button(popup, text='Next', command=lambda:toset.set(True))
    exit.pack(pady=5)
    label.wait_variable(toset)
    popup.destroy()

def ArchiveData(SN, loc):
    # i think this is all I can do, now sure how to do 4.26.5 and can not do 4.26.3
    # did not try to impliment 4.26.4b since I am a litle confused by the directions 

    # we can use the yes no function here 
    choice = tk.Toplevel()
    choice.title('Final Step')
    label = tk.Label(choice, text='Are you happy with those result and would\nlike to archive all the data and files?', font=("Comic Sans", 11))
    label.pack(pady=5)
    moveon = tk.BooleanVar()
    button = tk.Button(choice, text='Yes', command=lambda:moveon.set(True), font=('Comic Sans',11))
    button.pack(pady=5)
    button = tk.Button(choice, text='No', command=lambda:moveon.set(False), font=("Comic Sans", 11))
    button.pack(pady=5)
    label.wait_variable(moveon)
    
    saveOver = tk.BooleanVar(value=True)

    if moveon.get():
        start = time.time()
        popup('Notice', 'This will take a while \nafter you hit next.')

        key = SN[-6:-4]
        options = {'36':'1.2k+','12':'1.2k','24':'2.4k','33':'3.3k'}
        if key in options.keys():
            layer = options[key]
        else:
            layer = 'Incoherent'

        if 'Mx' in os.listdir(r'C:\\'+ SN):
            shutil.rmtree(r'C:\\'+ SN + r'\\Mx')
        shutil.copytree(r'C:\\ProgramData\\Zygo\\Mx', loc + r'\\Mx')

        newpath = r'\\midfile01\\Departments\\Archives\\Qualifire\\System Data\\' + layer + r'\\' + SN[-7] + r'in'

        if SN in os.listdir(newpath):
            # moves old data to old folder
            shutil.move(newpath + r'\\' + SN, newpath + r'\\old')
        shutil.move(loc, newpath)

        shutil.rmtree(r'C:\\tmp')
        os.mkdir(r'C:\\tmp')
        print('4.26 ARCHIVE DATA Complete')
        end = time.time()
        popup('Archive Timer', f'Time to complete this test \nwas {(end-start):.5} seconds.')

    """ #################### WHERE TO PUT THE EMAIL #################### """

    return saveOver.get()

window=Window()