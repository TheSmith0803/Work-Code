# MetSuite (Under Construction)

## <span style="color: blue;">Main MetSuite Module</span>

## <span style="color: blue;">MxIO Module</span>

__The purpose of this module is to facilitate application state in a way that is more expandable and flexible (and less error prone) than annotations in Mx.__

### <span style="font-family: 'Consolas'; color: cornflowerblue;">MxIO class</span>

### <span style="color: crimson;">Constructor</span>

example object creation with MxIO.py

```py
temp = MxIO(input_dict:dict, datebool:bool, path:str)
```

This sets up the parameters for the object, which will be used to edit and update data in the text file to which the created object is associated.

__parameter 2: datebool__ (_boolean_)

A boolean to determine the writing of todays date at the top of the text file.<br>
Input is a simple True or False.

__parameter 1: input_dict__ (_dictionary_)

Must be a dictionary. Here you will identify your keys (identifiers) and your starting values for the text file.<br>
NOTE: Ensure all keys and values are of type STRING
##### Example of input dictionary

```py
info = {
    "Part Number": "NULL",
    "Serial Number": "NULL",
    "PVr": "0",
}
```

__parameter 3: path__ (_string_)

The path to text file to be created. If the path does passed does not exist, it will be created.<br>
Every instance of the MxIO class will be associated with the text file it creates.<br>
All operations done on that class instance will be affecting the associated text file.

##### Example of viable path

```py
path = "C:\\Users\\ZygoBro\\test\\test.txt"
```

NOTE: if the last element in your path does NOT end in ".txt", this will cause an error.<br>
(maybe automatic appending will be implemented)

### <span style="color: crimson;">Methods</span>

For doing operations on an <span style="font-family: 'Consolas'">MxIO()</span> object




#### `MxIO().get(self, key: str)`

_returns_ a string of the input key. If the key does not exist, returns a KeyError 

__parameter 1: key__ (_string_)

The key you want to retrieve from a given set of data.




#### `MxIO().update(self, key: str, value: str)`

_no return_

Updates the data set. Typing a key that already exists will change that current keys value.
Typing a new key will add a new key to the data set.

__parameter 1: key__ (_string_)

The key you wish to create or identify.

__parameter 2: value__ (_string_)

The changed value you wish to apply to your defined key.




#### `MxIO().remove(self, key: str)`

_no return_

Removes the identified key and associated value.

__parameter 1: key__ (_string_)

The key you wish to remove from the data set.

#### `MxIO().print_all_data(self)`

_no return_

A simple method that prints the whole data set as a dictionary to the console for debugging.

#### Example Program

```py
from MxIO import *

#path and dict to for txt object creation
test_txt = "text.txt"
dictionary = {
    "one": "foo",
    "two": "bar",
}

#create object
io = MxIO(dictionary, True, test_txt)

#changes the key "one" to hold a value of "hi mom"
io.update("one", "hi mom")

#removes the key "two" along with its assosiated value from the data set.
io.remove("two")

#appends a new key value pair to the data set with a key of "three" and corresponding value "bar"
io.update("three", "bar")

#prints a dictionary with all values to the console
io.print_all_data()

```

### OUTPUT:

```py
{'Date': '03-06-25', 'one': 'hi mom', 'three': 'bar'}
```