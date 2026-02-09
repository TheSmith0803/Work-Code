#-*- coding: utf-8 -*-
#version 1.0.0 (specific to ATP-0011, due to original writing of these scripts)
#Written by Ethan Smith

from datetime import date
import os

class MxIO:

    #constructor takes the place of the text file
    def __init__(self, path:str="test.txt", datebool:bool=False, input_dict:dict={}):
        self.path = path
        self.input_dict = input_dict
        self.datebool = datebool

        #create new txt file if it does not exist
        if not os.path.exists(path):
            with open(path, "w") as P:

                if datebool:
                    raw_date = str(date.today())
                    year = raw_date[2:4]
                    day_month = raw_date[5:]
                    today = day_month + "-" + year
                    P.writelines("Date: " + today + "\n")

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
            print(f"\n Unchanged Data: {data}")
            for key1 in input_dict:
                for key2 in data:
                    if key1 == key2:
                        if input_dict[key1] != data[key1]:
                            data[key1] = input_dict[key1]
            
            with open(path, "w") as P:

                if datebool and not data['Date']:
                    raw_date = str(date.today())
                    year = raw_date[2:4]
                    day_month = raw_date[5:]
                    today = day_month + "-" + year
                    P.writelines("Date: " + today + "\n")

                for key in data:
                        try:
                            P.writelines(str(key) + ": " + str(data[key]) + "\n")
                        except TypeError:
                            raise TypeError("Make sure the keys and values in your dictionary are of data type STRING")

            print(f"\n Changed Data: {data}")

    #to check if the key and value are both strings
    #and that the Date keyword cannot be used
    @staticmethod
    def _value_check(key:str, value:str):
        if not isinstance(key, str):
            raise TypeError("Your key must be of data type STRING")
        if not isinstance(value, str):
            value = str(value)
        if key == "Date":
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
        if not isinstance(key, str):
            raise TypeError("Reference to key must be of data type STRING.")
        
        data = MxIO._create_dict(self)

        del data[key]

        MxIO._write_data(self, data)

    #delete the text file
    def destroy(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    #prints current data to console
    def print_all_data(self):
        data = MxIO._create_dict(self)
        print(data)
