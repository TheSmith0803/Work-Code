import sys
sys.path.insert(0, r'C:\ProgramData\Zygo\Mx\Scripting')
sys.path.insert(1, r'C:\Repos\New_Repos\MetSuite')
sys.path.append(r'C:\Custom_Apps\MetSuite')

from zygo import mx, instrument
from zygo.core import MxError
from zygo import connectionmanager as cm

import csv
import os
import shutil
from datetime import datetime
import atexit
import json
from MxIO import MxIO

class DatabaseAuthor(MxIO):
    """
    This class automates the entry of information into a csv database
    about metrology tests that occur throught the building.

    If there are missing entries in any of the csv files, they will be 
    cross checked, and updated accordingly.
    """
    _MAJ_FORMAT = ['InstSN','PN', 'SN', 'Spec', 'PassFail', 'InProcess', 'Procedure', 'StartDate', 'EndDate', 'Time']
    _MIN_FORMAT = ['PN', 'SN', 'Spec', 'PassFail', 'InProcess', 'Procedure', 'StartDate', 'EndDate', 'Time']

    def __init__(self):

        #load in cfg for instance variables
        csv_author_path = os.path.dirname(__file__)#ensures cfg loads from same directory
        with open(os.path.join(csv_author_path, 'cfg.json'), 'r', encoding='utf-8') as f:
            cfg = json.load(f)

        #check if system is dev or not
        pcs = cfg['debug_profiles']
        current_pc = os.getenv('COMPUTERNAME')
        
        env = "production"
        if current_pc in pcs:
            env = "dev"

        if not cm._connected and env != "dev":
            try:
                cm.connect()
            except:
                raise MxError(reason='No valid connection to Mx')

        self._CSV_BACKUP_LOC = cfg[env]['csv_backup_loc']

        #INSTANCE LEVEL CONSTANTS
        #internal switch for checking if an entry is currently open or closed
        self._IN_PROCESS = 0
        self._CURRENT_YEAR = str(datetime.now().strftime("%Y"))

        
        if env == "production":
            try:
                self._INST_SN = mx.get_attribute_string(('System', 'Info', 'System Serial Number'))
            except:
                #ensure measurement mode is set to form for measurement
                last_mea_mode = mx.get_control_string(("Instrument", "Measurement Setup", "Measurement Type"))
                if last_mea_mode != "Form":
                    mx.set_control_string(("Instrument", "Measurement Setup", "Measurement Type"), "Form")
                #store last measurement mode so it can be reset
                last_mode = str(mx.get_control_string(("Instrument", "Measurement Setup", "Measure Mode")))
                mx.set_control_string(("Instrument", "Measurement Setup", "Measure Mode"), "Intensity")
                instrument.measure()
                mx.set_control_string(("Instrument", "Measurement Setup", "Measure Mode"), last_mode)
                mx.set_control_string(("Instrument", "Measurement Setup", "Measurement Type"), last_mea_mode)
                self._INST_SN = mx.get_attribute_string(('System', 'Info', 'System Serial Number'))
        else:
            self._INST_SN = cfg[env]['inst_sn']
        

        #official CSV locations
        self._CSV_LOCATIONS = cfg[env]['csv_locations']
        self._CSV_LOCATIONS = [date.replace('{CURRENT_YEAR}', str(self._CURRENT_YEAR)) for date in self._CSV_LOCATIONS]

        self._MAJ_CSV_FILENAME = r'\met_test_db.csv'
        self._MIN_CSV_FILENAME = fr'\{self._INST_SN}_test_db.csv'
        #store csv paths in variables and put those variables in list for iteration 
        self._MAJ_CSV_DB     = self._CSV_LOCATIONS[0] + self._MAJ_CSV_FILENAME
        self._MIN_CSV_DB_NET = self._CSV_LOCATIONS[1] + self._MIN_CSV_FILENAME
        self._MIN_CSV_DB_LOC = self._CSV_LOCATIONS[2] + self._MIN_CSV_FILENAME

        self._CSV_FILEPATHS = [self._MAJ_CSV_DB, self._MIN_CSV_DB_NET, self._MIN_CSV_DB_LOC]

        self._MAJ_DATA = {}
        self._MIN_DATA = {}
        
        #get the start time of script instance
        self._START_TIME = datetime.now().isoformat()
        self._END_TIME = None

        atexit.register(self._interruption)
        self._instantiate_csv()#ensure all paths and csvs exist
        self._format_check_csv()#ensure format matches hardcoded format
        self._backup_csv()#backup csvs to backup location

        #create state holding object -- inherited from MxIO
        #can put other internal state data in here if necessary
        self._GLOBAL_STATE_TXT_PATH = fr'C:\ProgramData\Metrology\{self._INST_SN}_global.txt'
        if not os.path.exists(self._GLOBAL_STATE_TXT_PATH):
            super().__init__(path=self._GLOBAL_STATE_TXT_PATH, datebool=True, input_dict={
                'InstSN': self._INST_SN,
                'PN': 'X',
                'SN': 'X', 
                'Spec': 'X',
                'PassFail': 'X',
                'InProcess': self._IN_PROCESS,
                'Procedure': 'X',
                'StartDate': 'X',
                'EndDate': 'X',
                'Time': '0',
            })
        else:
            super().__init__(path=self._GLOBAL_STATE_TXT_PATH)
            if not int(self.get('InProcess')):
                self.update('Time', 0)

        self._populate_instance()#load all data into dictionaries for useage

    #will be called if the script is interrupted or if it ends before closing the entry
    def _interruption(self) -> None:
        """
        docstring
        """
        #get the time at the time of interruption
        stop_time = datetime.now().isoformat()
        time_elapsed = None
        if self._START_TIME != None:
            time_elapsed = (datetime.strptime(stop_time, f"%Y-%m-%dT%H:%M:%S.%f") - datetime.strptime(self._START_TIME, f"%Y-%m-%dT%H:%M:%S.%f")).total_seconds()
            time_elapsed += float(self.get('Time'))
        #write elapsed time to MxIO object
        self.update('Time', time_elapsed)
        print('atexit hit')

    #function to initialize all paths and csvs, and ensure they are in the correct format 
    def _instantiate_csv(self) -> None:

        for file in self._CSV_LOCATIONS:
            if not os.path.exists(file):
                os.makedirs(file)
            else:
                pass
                #print(f"PATH EXISTS: {file}")
        #if any CSVs do not exist, create them
        for csv_file in self._CSV_FILEPATHS:
            #check if writing to major or minor
            if csv_file == self._MIN_CSV_DB_NET or csv_file == self._MIN_CSV_DB_LOC:
                list_format = self._MIN_FORMAT
            else:
                list_format = self._MAJ_FORMAT

            #author new csvs that do not exist yet
            if not os.path.exists(csv_file):
                #format csv
                with open(csv_file, "w", newline='') as file:
                    csv_writer = csv.writer(file)
                    csv_writer.writerow(list_format)

    def _format_check_csv(self) -> None:
        
        temp_data_dict = {}
        for csv_file in self._CSV_FILEPATHS:
            #check if writing to major or minor
            if csv_file == self._MIN_CSV_DB_NET:
                csv_loc = 'minor_network' 
                list_format = sorted(self._MIN_FORMAT)
            elif csv_file == self._MIN_CSV_DB_LOC:
                list_format = sorted(self._MIN_FORMAT)    
                csv_loc = 'minor_local' 
            else:
                list_format = sorted(self._MAJ_FORMAT)
                csv_loc = 'major_network' 

            csv_list = []
            with open(csv_file, "r") as file:
                csv_reader = csv.reader(file)
                csv_list = sorted(list(csv_reader)[0])

            data_change = False
            #if the format has changed update the csvs to include new data
            if len(list_format) > len(csv_list):
                for index, header in enumerate(list_format):
                    
                    if header not in csv_list:
                        csv_list.append(header)
                        csv_list = sorted(csv_list)
                        temp_data_dict = self._create_dict_from_csv(csv_file)
                        temp_data_dict[header] = ['X' for i in range(len(temp_data_dict['PN']))]
                        data_change = True
                        #print(temp_data_dict)
                    #if the csv contains a header not in the format list, throw error
                    if header != csv_list[index]:
                        raise Exception(f'A csv file has an extra header: {csv_loc}\n\nPATH: {csv_file}\nHEADER: {header}\n\n')
            
            if data_change:
                temp_csv = self._CSV_LOCATIONS[0] + '\\temp.csv'
                with open(temp_csv, 'w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(temp_data_dict.keys())
                    dict_list_len = []
                    #check that all lists are the same length
                    for k in temp_data_dict:
                        dict_list_len.append(len(temp_data_dict[k]))
                    len_bool = all(length == dict_list_len[0] for length in dict_list_len)
                    if not len_bool:
                        raise Exception('All entries not the same length')
                    #can use PN because we already cross checked each lists length
                    entry = []
                    for index in range(len(temp_data_dict['PN'])):
                        for k in temp_data_dict:
                            entry.append(temp_data_dict[k][index])
                        writer.writerow(entry)
                        entry.clear()
                        

                if csv_loc == 'major_network':
                    shutil.copy2(temp_csv, self._CSV_FILEPATHS[0])
                    os.remove(temp_csv)
                    self._MAJ_DATA = temp_data_dict
                elif csv_loc == 'minor_network':
                    shutil.copy2(temp_csv, self._CSV_FILEPATHS[1])
                    os.remove(temp_csv)
                    self._MIN_DATA = temp_data_dict
                else:
                    shutil.copy2(temp_csv, self._CSV_FILEPATHS[2])
                    os.remove(temp_csv)
                    self._MIN_DATA = temp_data_dict

            else:
                pass
                #print(f'format check successful: {csv_file}')
    
    #will store all previous data within the class instance to be written back in at the closing of the entry
    def _populate_instance(self) -> None:
        
        if int(self.get('InProcess')):
            print('loading instance from json')
            with open(r'C:\ProgramData\Metrology\major_data.json', 'r') as f:
                self._MAJ_DATA = json.load(f)
            with open(r'C:\ProgramData\Metrology\minor_data.json', 'r') as f:
                self._MIN_DATA = json.load(f)
        else:
            self._MIN_DATA = self._create_dict_from_csv(self._MIN_CSV_DB_NET)
            self._MAJ_DATA = self._create_dict_from_csv(self._MAJ_CSV_DB)
    
    #function to run in constructor to save copy of existing CSVs elsewhere
    def _backup_csv(self) -> None:
        #ensure backup location exists
        if not os.path.exists(self._CSV_BACKUP_LOC):
            os.makedirs(self._CSV_BACKUP_LOC)
        #copy all files to backup location
        for r, d, f in os.walk(self._CSV_LOCATIONS[0]):
            if f != []:
                for i in f:
                    shutil.copy2(r + "\\" + i, self._CSV_BACKUP_LOC)

    #used to create a dictionary of each piece of data 
    def _create_dict_from_csv(self, csv_path: str) -> dict:
        #validate input
        if not isinstance(csv_path, str):
            raise TypeError("csv_path argument must be of type str")
        if not csv_path.endswith(".csv"):
            raise ValueError("csv_path must be path to a .csv file")

        with open(csv_path, 'r', newline="") as file:
            reader = csv.reader(file)
            rows = list(reader)
        #check if csv is empty 
        if not rows:
            raise Exception("cannot pass in empty csv")
        #separate headers and data information
        headers = rows[0]
        data_rows = rows[1:]

        #build return dict
        return {header: [row[i] for row in data_rows] for i, header in enumerate(headers)}

    def _verify_field_lens(self, data_dict, db_string) -> int:
        len_list = []
        for key in data_dict:
            len_list.append(len(data_dict[key]))
        if not all(item == len_list[0] for item in len_list):
            raise RuntimeError(f'Entry length error in {db_string} database, fields do not have the same amount of entries')
        #if successful return the field lengths
        return len_list[0]

    #this function assumes that both dictionaries have the same exact structure,
    #which is the only way it will be used
    def _verify_and_adjust_dictionaries(self, dict1 : dict, dict2: dict) -> tuple[dict, dict]:
        dict1_entries = []
        for index in range(len(list(dict1.values())[0])):
            dict1_entries.append([dict1[key][index] for key in dict1])
        dict2_entries = []
        for index in range(len(list(dict2.values())[0])):
            dict2_entries.append([dict2[key][index] for key in dict2])
        
        for row in dict1_entries:
            if row not in dict2_entries:
                dict2_entries.append(row)

        for row in dict2_entries:
            if row not in dict1_entries:
                dict1_entries.append(row)

        final_dict1 = {v[0]: list(v)[1:] for v in zip(dict1.keys(), *dict1_entries)}
        final_dict2 = {v[0]: list(v)[1:] for v in zip(dict2.keys(), *dict2_entries)}
        
        return final_dict1, final_dict2

    def _sort_by_start_date(self, input_dict: dict) -> dict:
        #this comprehnsion essentially converts all startdate strings into datetime obj and assigns them an index
        sorted_start_times = [[datetime.strptime(time, f"%Y-%m-%dT%H:%M:%S.%f"), index] for index, time in enumerate(input_dict['StartDate'])]
        #that list is then sorted via the datetime obj, indicies stay with their associated datetime obj
        sorted_start_times = sorted(sorted_start_times, key=lambda x: x[0])
        output_dict = {}
        for key in input_dict:
            output_dict[key] = []
            for index, val in enumerate(input_dict[key]):
                output_dict[key].extend([input_dict[key][sorted_start_times[index][1]]])
        return output_dict
                
    #should never have to write inst SN
    #arguments should be in proper order
    #will update the CSV 
    #TODO: actually implement this
    def _write_to_csv(self, *, 
                      PN = 'X', #part number 
                      SN = 'X', #serial number
                      Spec = 'X', #measured value
                      PassFail = 'X', #wether the part passed or failed
                      InProcess = 'X', #wether or not a measurement is in progress
                      Procedure = 'X', #procedure used for given test
                      StartDate = 'X', #when the test was started
                      EndDate = 'X', #when the test was finished
                      Time = '0', #total time elapsed during active portions of test
                      ) -> None:

        #unpack function args into modifiable dictionary
        dictionary = locals()
        args_dict = {}
        for k in dictionary:
            if k != 'self':
                args_dict[k] = dictionary[k]

        #update maj and min data dicts first
        for key in self._MAJ_DATA:
            if key == 'InstSN':
                self._MAJ_DATA[key][-1] = self._INST_SN
            elif key != 'self' and key != 'args_dict':
                self._MAJ_DATA[key][-1] = args_dict[key]
                self._MIN_DATA[key][-1] = args_dict[key]

        #gen generic csv filepath
        csv_directory = self._CSV_LOCATIONS[0]

        #write to temp csv
        temp_csv = [csv_directory + '\\temp_min.csv', csv_directory + '\\temp_maj.csv']
        for curr_csv in temp_csv:
            #set headers
            #print(os.path.abspath(csv_file))
            if curr_csv == temp_csv[1]:
                data = self._MAJ_DATA
            else:
                data = self._MIN_DATA

            #if another csv is currently spawned, spawn another with a count on the name
            if os.path.exists(curr_csv):
                #iterate a count on the end of each CSV and name accordingly
                count = 1
                while os.path.exists(curr_csv):
                    split_path = list(os.path.splitext(curr_csv))
                    split_path[0] = split_path[0] + f'_{count}'
                    curr_csv = ''.join(split_path)
                    count += 1
        
            with open(curr_csv, 'w', newline='') as f:
                writer = csv.writer(f)
                #write header
                headers = [k for k in data.keys()]
                writer.writerow(headers)
                #check that all lists are the same length
                len_list = []
                for k in headers:
                    len_list.append(len(data[k]))
                len_bool = all(length == len_list[0] for length in len_list[1:])
                if not len_bool:
                    raise RuntimeError("Entries are not the same length!")
                
                #write values
                for index in range(len_list[0]):
                    entry = []
                    for cur_list in data.values():
                        entry.append(cur_list[index])
                    writer.writerow(entry)
                    
            #TODO: copy temp CSVs to real CSV locations (atomic writes)
            if data == self._MAJ_DATA:
                shutil.copy2(curr_csv, self._CSV_FILEPATHS[0])
                os.remove(curr_csv)
            else:
                shutil.copy2(curr_csv, self._CSV_FILEPATHS[1])
                shutil.copy2(curr_csv, self._CSV_FILEPATHS[2])
                os.remove(curr_csv)

        #will evaluate spec based upon passed in parameters
    def evaluate_spec(
        self, 
        csv_path: str, 
        measured_value: float, 
        *, 
        has_range: bool = False, 
        spec_id: list = None
    ) -> bool:
        """
        Evaluate the PN's specification from a given CSV.
        
        spec_id arg determines what column values are retrieved from.
        If a matching value is not found, function will return False.

        spec_id format:
            if has_range:
                [pn_column_name, [low_spec_column, high_sepc_column]]
            else:
                [pn_column_name, spec_column_name]

        """
        if spec_id == None:
            raise ValueError('spec_id arg is required.')

        #check that open_entry has been called
        if not self._IN_PROCESS:
            raise RuntimeError("You must open an entry before calling evaluate_spec()")
        
        if not isinstance(spec_id, (list, tuple)):
            raise TypeError('spec_id must be of type list')

        #check format of spec id
        if len(spec_id) != 2: 
            raise ValueError('spec_id is not properly formatted.')
        
        if has_range: 
            if not isinstance(spec_id[1], (list, tuple)) or len(spec_id[1]) != 2:
                raise ValueError(
                    'For range=True, spec_id must be [pn_column, [low_spec, high_spec]].'
                    ) 

        pn_col = spec_id[0]

        self._MAJ_DATA['Spec'][-1] = measured_value
        self._MIN_DATA['Spec'][-1] = measured_value
        self.update('Spec', measured_value)

        found_match = False

        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row[spec_id[0]] == self.PN:
                    continue
                
                found_match = True

                if not has_range:
                    limit = float(row[spec_id[1]])
                    passed = measured_value < limit
                else:
                    low_limit, high_limit = float(row[spec_id[1][0]]), float(row[spec_id[1][1]])
                    passed = measured_value > low_limit and measured_value < high_limit 
                
                self._MAJ_DATA['PassFail'][-1] = passed
                self._MIN_DATA['PassFail'][-1] = passed
                self.update('PassFail', passed)
        

        if not found_match:
            print('no matching part numbers were found for evaluate_spec method.')

        return found_match

    #function to open and begin an entry to the database
    def open_entry(self, PN : str = None, SN : str = None, procedure : str = 'X') -> None:

        """
        Starts the timer and instantiates database entry.
        Arguments determine what will be stored in the database.
        Arg number 3 is optional. Should be the procedure being used.
        """

        self.PN = PN
        self.SN = SN
        self.update('PN', PN)
        self.update('SN', SN)
        
        self._IN_PROCESS = int(self.get('InProcess'))
        if not self._IN_PROCESS:
            self.update('InProcess', 1)
            self._IN_PROCESS = 1
        
        if self.get('StartDate') == 'X': #only update start date in state obj if it has not yet been updated
            self.update('StartDate', self._START_TIME)
        
        Spec = self.get('Spec')
        PassFail = self.get('PassFail')
        EndDate = self.get('EndDate')
        Time = float(self.get('Time'))

        
        #put all args in a list so they can be iterated over and compared with current data
        arg_list = [PN, SN, Spec, PassFail, self._IN_PROCESS, procedure, self._START_TIME, EndDate, Time]

        #make sure user does not include the delimiter in their data
        for i in arg_list:
            try:
                for j in i:
                    if j == ',':
                        raise Exception('You cannot have commas in your data!')
            except TypeError:
                pass
            except Exception as e:
                print(f'Error: {e}')

        #ensure the first two arguments have input
        if PN == None or SN == None:
            raise Exception("You must pass at least PN and SN to create an entry")

        #get and write all input data to instance dictionaries
        index = 0
        self._MAJ_DATA['InstSN'].append(self._INST_SN) #append new instsn
        for k in self._MAJ_DATA:
            if k != 'InstSN' and index < len(arg_list): #arg_list and _MIN_FORMAT must match!
                if self._MAJ_DATA[k] == '': #this if block is only called if there is no data in the csvs at all
                    self._MAJ_DATA[k] = [arg_list[index]] #list format required for writing to CSV
                    self._MIN_DATA[k] = [arg_list[index]] 
                    index += 1
                else: #this is what will be called most of the time
                    self._MAJ_DATA[k].append(arg_list[index])
                    self._MIN_DATA[k].append(arg_list[index]) #append rest of pertinent data
                    index += 1
                self.update(k, self._MAJ_DATA[k][-1])
        
        with open(r'C:\ProgramData\Metrology\major_data.json', 'w') as f:
            json.dump(self._MAJ_DATA, f)
        with open(r'C:\ProgramData\Metrology\minor_data.json', 'w') as f:
            json.dump(self._MIN_DATA, f)
        #NOTE: if you do not close the entry, the data will not be written to the database!

    #this function will collect information for the end of the test
    def close_entry(self) -> None:
        """
        Finalize database entry, verify that all unique entries are accounted for. 
        Writes to all applicable CSVs.    
        """
        if not int(self.get('InProcess')):
            return

        #place logic for time calculation here
        self._END_TIME = datetime.now().isoformat()
        self.update('EndDate', self._END_TIME)

        #gets the time elapsed from the start of the test to the end of the test
        time_elapsed = (datetime.strptime(self._END_TIME, f"%Y-%m-%dT%H:%M:%S.%f") - datetime.strptime(self.get('StartDate'), f"%Y-%m-%dT%H:%M:%S.%f")).total_seconds()
        self.update('Time', time_elapsed)
        #turn in process flag off
        self._IN_PROCESS = 0
        #write entry to CSV files

        major_csv, minor_csv1, minor_csv2 = None, None, None
        
        #cross checking for extra entries in other CSVs
        for csv_path in self._CSV_FILEPATHS:
            csv_dict = self._create_dict_from_csv(csv_path=csv_path)
            if 'InstSN' in csv_dict.keys():
                major_csv = csv_dict
            else:
                if minor_csv1 is None:
                    minor_csv1 = csv_dict
                else:
                    minor_csv2 = csv_dict
        
        
        major_csv_other = {}
        #remove all unrealted entries from major_csv
        keep_indices = [i for i, sn in enumerate(major_csv['InstSN']) if sn == self._INST_SN]
        for key in major_csv:
            major_csv_other[key] = [major_csv[key][i] for i in range(len(major_csv[key])) if i not in keep_indices]
        for key in major_csv:  
            major_csv[key] = [major_csv[key][i] for i in keep_indices]    
        #print(major_csv_other)
        
        del major_csv['InstSN'] #remove inst_sn from major data for comparison to minor data

        #verify field lengths all match within each database
        maj_len  = self._verify_field_lens(major_csv, 'major')
        min_len1 = self._verify_field_lens(minor_csv1, 'minor network')
        min_len2 = self._verify_field_lens(minor_csv2, 'minor local')

        #verify that the minor csvs are of the same length
        if min_len1 == min_len2:
            min_len = min_len1
        #make minor csv corrections if they are not. must happen before maj corrections
        else:
            print('minor network csv != minor local csv')
            minor_csv1, minor_csv2 = self._verify_and_adjust_dictionaries(minor_csv1, minor_csv2)
            min_len = self._verify_field_lens(minor_csv1, 'minor local')#aquire field len again after adjustment
            minor_csv = minor_csv1
            minor_csv = self._sort_by_start_date(minor_csv)
            curr_entry = []
            for key in self._MIN_DATA:
                curr_entry.append([key, self._MIN_DATA[key][-1]]) #get key value pair for last entry
            self._MIN_DATA = minor_csv #update minor csv
            for item in curr_entry:
                self._MIN_DATA[item[0]].append(item[1]) #re add current entry

        #local and network individual csvs should match now, compare only one to the major csv
        minor_csv = minor_csv1
        if maj_len > min_len:
            print('maj len > min_len')
            #add all not matching entries from maj dict to min dict
            major_csv, minor_csv = self._verify_and_adjust_dictionaries(major_csv, minor_csv)
            self._verify_field_lens(minor_csv, 'reconciled minor')
            minor_csv = self._sort_by_start_date(minor_csv)
            curr_entry = []
            for key in self._MIN_DATA:
                curr_entry.append([key, self._MIN_DATA[key][-1]]) #get key value pair for last entry
            self._MIN_DATA = minor_csv #update minor csv
            for item in curr_entry:
                self._MIN_DATA[item[0]].append(item[1]) #put the current entry back in

        elif maj_len < min_len:
            print('maj len < min_len')
            major_csv, minor_csv = self._verify_and_adjust_dictionaries(major_csv, minor_csv)
            self._verify_field_lens(major_csv, 'reconciled major')
            
            #get amount of the current instruments entries
            amt_min_entry = len(list(self._MIN_DATA.values())[0])
            print(f'\namt min entry: {amt_min_entry}\n')
            for k, v in major_csv.items():
                pass
            #reconstruct the InstSN field
            items = list(major_csv.items())
            items.insert(0, ("InstSN", []))
            major_csv = dict(items)
            for entry in range(amt_min_entry - 1): #minus 1 becuase range starts at 0
                major_csv['InstSN'].append(self._INST_SN)
            #add old data from other instruments back
            for k in major_csv:
                major_csv[k].extend(major_csv_other[k])
            
            #get current entry and apply it to the end of the newly constructed dict
            curr_entry = []
            for key in self._MAJ_DATA:
                curr_entry.append([key, self._MAJ_DATA[key][-1]]) #get key value pair for last entry
            self._MAJ_DATA = major_csv
            for field in curr_entry:
                self._MAJ_DATA[field[0]].append(field[1]) #sort by date
        else:
            #change to a proper logger at some point
            #print('everything is fine') #they are equal, no change needed
            pass
            
        
        #sort all entries by date before writing to the csvs
        self._MIN_DATA = self._sort_by_start_date(self._MIN_DATA)
        self._MAJ_DATA = self._sort_by_start_date(self._MAJ_DATA)
        #one final sanity check for field lengths
        self._verify_field_lens(self._MIN_DATA, 'min data final check')
        self._verify_field_lens(self._MAJ_DATA, 'maj data final check')

        self._write_to_csv(
                            PN=self._MAJ_DATA["PN"][-1],
                            SN=self._MAJ_DATA["SN"][-1],
                            Spec=self._MAJ_DATA["Spec"][-1],
                            PassFail=self._MAJ_DATA["PassFail"][-1],
                            InProcess=self._IN_PROCESS,
                            Procedure=self._MAJ_DATA['Procedure'][-1],
                            StartDate=self._START_TIME,
                            EndDate=self._END_TIME,
                            Time=time_elapsed
                          )
        
        #unregister exit function
        atexit.unregister(self._interruption)
        os.remove(r'C:\ProgramData\Metrology\major_data.json')
        os.remove(r'C:\ProgramData\Metrology\minor_data.json')
        for key in self._MAJ_DATA:
            self.update(key, self._MAJ_DATA[key][-1])
        self.archive(fr'\\midfile01\departments\Metrology MFG\metrology_db_state_archive\{self._INST_SN}', countbool=True)
        self.destroy()

if __name__ == '__main__':
    for i in range(100):
        print(f'entry: {i}')
        test = DatabaseAuthor()
        test.open_entry('654', '12', 'brrrap')
        test.close_entry()

    
    