# loading old artifact data 
# made by Casey Provitera 

from zygo.core import *
from zygo import mx
import zygo.connectionmanager as cm
import tkinter as tk
from tkinter import filedialog
import os

cm.connect()

def loadSlices(): 

    ArtPath = filedialog.askdirectory(title="Folder with Artifact")

    have = os.listdir(ArtPath)
    setx = False
    setName = ''
    datx = False
    dataName = ''
    for file in have:
        if file.endswith('.setx'):
            setx = True
            setName = file
        if file.endswith('.datx'):
            datx = True
            dataName = file
    
    if setx and datx:
        mx.load_data(dataName)
        mx.load_settings(setName)
    else:
        if not setx and datx:
            popup('Missing Settings', 'No settings file to load in destination')
        if setx and not datx:
            popup('Missing Data', 'No data file to load in destination')
        if not setx and not datx:
            popup('Missing Both', 'No settings or data \nfile to load in destination')

def popup(title, alert):
    popup = tk.Tk()
    popup.title(f'Warning, {title}')
    popup.geometry('300x150')
    label = tk.Label(popup, text=alert, font=('Comic Sans', 11))
    label.pack(pady=5)
    toset = tk.BooleanVar()
    exit = tk.Button(popup, text='Next', command=lambda:toset.set(True))
    exit.pack(pady=5)
    label.wait_variable(toset)
    popup.destroy()
    
loadSlices()