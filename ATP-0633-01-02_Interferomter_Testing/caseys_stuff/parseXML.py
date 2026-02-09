# getting system type from an XML file
# Copyright Casey Provitera 2025

import xml.etree.ElementTree
def getSystype():
	treeFile = xml.etree.ElementTree.parse(r'C:\ProgramData\Zygo\Mx\Cfg\InstrumentSettings.config') # this path should stay the same always since there is no SN involved in it
	ocm = treeFile.find('OCM')
	#print(ocm)
	data = ''
	for el in ocm:
		# we need to check both the tag and attribute since only add tags have name attributes
		if el.tag == 'add' and el.attrib['name'] == 'Mainframe': 
			print(el.attrib['value'])
			data = el.attrib['value'].split(',')
	
	# we now have the appeture size in inches and the type of the system 
	appsize = data[0][0]
	appName = data[0][3:]
