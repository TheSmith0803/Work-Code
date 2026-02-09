# Copies file structure over from network drive onto machine computer 
# made by Casey Provitera 2025

from zygo.core import *
from zygo import instrument
import zygo.connectionmanager as cm
import tkinter as tk
import shutil 

cm.connect()

def popup(title, alert):
    popup = tk.Tk()
    popup.title(f'Warning, {title}')
    popup.geometry('450x350')
    label = tk.Label(popup, text=alert, font=('Comic Sans', 11))
    label.pack(pady=5)
    toset = tk.BooleanVar()
    exit = tk.Button(popup, text='Next', command=lambda:toset.set(True))
    exit.pack(pady=5)
    label.wait_variable(toset)
    popup.destroy()

def main():
    # literally jut taking the files from the network drive and copying them onto the computer
    popup('Alert', 'Make sure Mx is open.')
    SN = instrument.get_system_serial_number()
    shutil.copytree(r'\\midfile01\\Departments\\Archives\\Qualifire\\Manufacturing ATP', fr'C:\\{SN}\\Manufacturing ATP')
    shutil.copytree(r'\\midfile01\\Departments\\Archives\\Qualifire\\Settings Files', fr'C:\\{SN}\\Settings Files')
    popup('Finished', 'Files should now be copied\nonto local machine.')
    

main()