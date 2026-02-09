#Main script to facilitate and abstract many digital processes 
#pertaining to interferometer testing, report generation, and automation. 
#Connects with Mx

#Written by Ethan Smith

#import stock python modules
import os
import sys
import time
import psutil
from pywinauto import *
#use sys module to access Mx specific modules
sys.path.insert(1, "C:\\ProgramData\\Zygo\\Mx\\Scripting")
from zygo import connectionmanager as cm    # type: ignore
from zygo import mx, ui                     # type: ignore
from zygo.core import ClientError           # type: ignore

#PyQt stuff



#main function
def main():
    
    mx_exe = r"C:\Program Files\Zygo\Mx\Bin\MainUI.exe"
    #opening Mx
    mx_check = (item.name() for item in psutil.process_iter() if item.name() == 'MainUI.exe')
    mx_check = list(mx_check)

    if "MainUI.exe" not in mx_check:
        os.startfile(mx_exe)

    #check if Mx is already open (trust issues)c
    count = 1
    mx_load = False
    while not mx_load:
        if count > 20:
            print('Unable to detect Mx')
            exit()
        try:
            Application(backend="win32").connect(title="Mx")
            print("Mx window open...")
            mx_load = True
        except:
            count += 1
            print("Looking for Mx window...")
            time.sleep(1)

    #get the pid of the current Mx process
    try:
        mx_open = (item.pid for item in psutil.process_iter() if item.name() == 'MainUI.exe')
        mx_pid = list(mx_open)[0]
        print(f"Mx PID: {mx_pid}")
        #print(f"Mx Check: {mx_check}")
        #create a process object to mess with? lol
        mx_process = psutil.Process(mx_pid)
        print(f"Mx open: {mx_process.is_running()}")
    except: 
        print("Something went wrong...\n"
              "Unable to find the PID of MainUI.exe")

    #connecting script to instance of Mx
    if not cm._connected:
        try:
            cm.connect()
            print("Connected to Mx")
        except ClientError as e:
            print(e.__cause__, e.__context__)
    else:
        print("Not connected to Mx")

    #open form app
    mx.open_application(r'C:\Program Files\Zygo\Mx\UserSetup\Apps\FormManufacturing.appx')
    

#"Analysis", "Slices", "Intensity Data (1)", "Radial Slices", "Slice 1", "Profile Parameters", "Height Parameters", "PV"
#^^ example of path required to get data from slices

if __name__ == '__main__':
    main()
