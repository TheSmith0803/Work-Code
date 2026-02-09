#-*- coding: utf-8 -*-
#version 1.0.2
#Written by Ethan Smith

######### CHANGE LOG #########

#7/16/2025 - Ethan Smith
#added archive function
#simplified datebool boolen in constructor
#added null value for value parameter in _value_check
#added _value_check to remove()
#added archive function

#7/21/2025
#added a counter to the archive method to create 
#new files with the same filename to iterate 
#upon a particular test
#small path creation changes

from datetime import date, datetime
import os
import shutil

class MxIO:

    #constructor takes the place of the text file
    def __init__(self, path:str="test.txt", datebool:bool=False, input_dict:dict={}):
        self.input_dict = input_dict
        self.datebool = datebool
        
        #ensure that input path ends with file ext .txt, if not, appened test.txt to the end of the path
        if not path.lower().endswith('.txt'):
            print(f"original path: {path}")
            path_list = path.split("\\")
            print(f"split path: {path_list}")
            path_list.append('test.txt')
            path = "\\".join(path_list)
            print(f"edited path: {path}")
            
        self.path = path #set final path

        #create new txt file if it does not exist
        if not os.path.exists(path):
            temp = path.split("\\")
            temp.pop(-1)
            final = "\\".join(temp)
            os.makedirs(final, exist_ok=True)
            with open(path, "w") as P:

                for key in input_dict:
                    try:
                        P.writelines(str(key) + ": " + str(input_dict[key]) + "\n")
                    except TypeError:
                        raise TypeError("Make sure the keys and values in your dictionary are of data type STRING")
        
        #if text file exists, update the existing data with changes.
        else:   
            print("Linking existing text file...")
            #get dict from existing txt file
            data = MxIO._create_dict(self)
            print(f"\n Unchanged Data: {self.print_all_data()}")
            for key1 in input_dict:
                for key2 in data:
                    if key1 == key2:
                        if input_dict[key1] != data[key1]:
                            data[key1] = input_dict[key1]
                    else:
                        pass
            
            with open(path, "w") as P:

                for key in data:
                        try:
                            P.writelines(str(key) + ": " + str(data[key]) + "\n")
                        except TypeError:
                            raise TypeError("Make sure the keys and values in your dictionary are of data type STRING")

            print(f"\n Changed Data: {data}")
        
        #datebool to put date and time at top of file
        if datebool:
            with open(path, "r+") as P:    
                #get the current date and time
                todaydate = date.today().strftime("%m-%d-%y")
                clock_time = datetime.now().strftime("%H:%M:%S")

                #write the date and time info while maintaining any data present in the file
                content = P.read()
                P.seek(0, 0)
                timestamp = f"Date and time: {todaydate} ||| {clock_time}\n"
                P.write(timestamp + content)

    #to check if the key and value are both strings
    #and that the Date keyword cannot be used
    @staticmethod
    def _value_check(key:str, value:str=None):
        if not isinstance(key, str):
            raise TypeError("Your key must be of data type STRING")
        
        if value == None:
            pass
        elif not isinstance(value, str):
            value = str(value)

        if key == "Date and time":
            raise NameError("Cannot edit date value.")
        return value

    #create dictionary to edit for updating of txt file
    def _create_dict(self):
        #open file and write all lines into dict
        file = open(self.path, "r")
        temp = file.readlines()
        file.close()
        data = {}

        for i in range(0, len(temp)):
            temp[i] = temp[i].replace("\n", "")
            split_data = temp[i].split(": ")
            data[split_data[0]] = split_data[1]

        return data

    #write data back to the file
    def _write_data(self, data:dict):
        with open(self.path, "w") as file:
            file.writelines(f"{str(key)}: {str(value)}\n" for key, value in data.items())

    #returns the value of the specified key
    def get(self, key:str):
        if not isinstance(key, str):
            raise TypeError("Reference to key must be of data type STRING.")
        
        data = MxIO._create_dict(self)

        if key not in data:
            raise KeyError(f"{key} does not exist in the current data set.")

        return data[key]

    #change existing data in txt file
    def update(self, key:str, value:str):
        value = MxIO._value_check(key, value)

        #open file and write all lines into dict
        data = MxIO._create_dict(self)

        data[key] = value

        MxIO._write_data(self, data)

    #remove specific key
    def remove(self, key:str):
        
        MxIO._value_check(key)

        if not isinstance(key, str):
            raise TypeError("Reference to key must be of data type STRING.")
        
        data = MxIO._create_dict(self)

        del data[key]

        MxIO._write_data(self, data)

    #delete the text file
    def destroy(self):
        if os.path.exists(self.path):
            os.remove(self.path)
    
    #archive file in current state to a defined location
    #if countbool set to True, will appened to base of txt file name in 'test_{count}.txt' format
    def archive(self, arch_path:str=r'C:\MxIO_Archive', countbool:bool=False):
        if not os.path.exists(arch_path):
            try:
                os.makedirs(arch_path)
            except Exception as e:
                print(f"Cannot create directory! Error:\n{e}")

        #make string to the new archived path
        path_list = self.path.split("\\")
        text_file_name = path_list[-1]
        new_path = arch_path + f"\\{text_file_name}"
        print(f"Path list: {path_list}\nText file name: {text_file_name}\nNew path: {new_path}")

        #TODO: turn this into something useful
        if countbool:
            #if there is already an archive, make a counter to iterate new files
            if os.path.exists(new_path):
                new_file = False
                count = 1
                while not new_file: 
                    base, root = os.path.splitext(text_file_name)
                    base = base + f"_{count}"
                    txt_file_componenets = [base, root]
                    text_file_count = "".join(txt_file_componenets)
                    new_path = arch_path + f"\\{text_file_count}"
                    if os.path.exists(new_path):
                        count += 1
                        print(f"{new_path} already exists, iterating...")
                    else:
                        new_file = True
                        shutil.copy2(self.path, new_path)
                        print("adding new file...")
            else:
                print("file does not exist yet, first instance created...")
                shutil.copy2(self.path, arch_path)
        else:
            if os.path.exists(new_path):
                raise FileExistsError(f"{text_file_name} already exists, set countbool argument to 'True' if you want to save iterations.")
            else:
                shutil.copy2(self.path, arch_path)

        #write to the directory
        print(f"Archived to {new_path}")
        

    #prints current data to console
    def print_all_data(self):
        data = MxIO._create_dict(self)
        print("\n")
        for key, value in data.items():
            print(f"{key}: {value}")
        print("\n")
        