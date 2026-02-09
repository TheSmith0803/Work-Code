@echo off
ROBOCOPY "C:\ProgramData\Zygo\Mx\Scripting\zygo" "C:\Python312\Lib\zygo" /mir
"C:\Python312\python.exe" "\\midfile01\Departments\Metrology MFG\Casey Provitera\ATP Report\InterferometerReportGen1.0.py"
RMDIR /S "C:\Python312\Lib\zygo"
