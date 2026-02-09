"""
ITF Script
This program sets the tolerances (red/green color coding) 
on the results according to the specifications for the 
current testing configuration, and sets up the ITF Report.
Author: Danette Fitzgerald

---------------MODIFICATION HISTORY----------------------------------
caseys version 7.28.25
    removed unneccesary functions to have their code called directly in main
    removed all manual input besides making a cavity
v0.1.15      07.29.25        DLF
    added EFSM camera modes    
v0.1.14      06.16.25        DLF
    added Qualifire 2.3 instrument type, added cm library to call script outside of Mx
v0.1.13      11.27.24        DLF
	added back in DynaFiz 1.4k specs with HD 1.2k specs
v0.1.12        09.27.24        DLF/RP
	added Ibex instrument type
v0.1.11        09.18.24        DLF
	added VF HD MST and VF HDX MST camera mode choices, added nominal lat res specs for non-1x zooms of Dynafiz/MST+/HDVFA so that nothing shows fail
v0.1.10        09.12.24        DG/DLF
	modularized code with functions to perform various calculations, auto-apply mask, modified to use zoom from Instrument/Encoded Zoom/Magnification
v0.1.9        09.11.24        DLF
	updated QF ITF specs so that results will be compared to specs rounded to 2 digits
v0.1.8        09.10.24        DLF
	updated QF 1.2k+ ITF specs to version10 and QF lat res specs
v0.1.7        09.04.24        DLF/DG
	changed zoom obtainment from instrument to data file
v0.1.6        08.20.24        DLF
	modified for use with Surface Processing rather than with Data Processing, added Qualifire lat res specs (not final yet)
v0.1.5        08.20.24        DLF
    added Qualifire instrument types (1.2+ 3xzoom specs not final yet), changed from checking camera size to checking camera mode
v0.1.4.1      08.15.24        DLF
	corrected 2 typos in 4" VF HD1.2 from High to Low
v0.1.4        05.10.24        DLF
    corrected typo from Horz to Horiz
v0.1.3        03.11.24        DLF
    corrected value of Vert_ITF_High for 4" Verifire from 1.89 to 5.9
v0.1.2        03.08.24        DLF
    corrected typo from Howiz to Horiz, added latres if statement for single-zoom systems, uncommented custom results
v0.1.1        03.07.24        DLF
    made instrument type for MST+ with boost camera, removed latres spec for non-1x zooms
v0.1.0        11.20.23        DLF
    changed all instrument types to spatial freq specs instead of nyquist specs
v0.0.9        04.04.23        DLF
	corrected spelling of Verifire HD Asphere (again?)
v0.0.8        02.17.23        DLF
	added instrument type DynaFiz with 1.4k camera, changed to spatial freq specs instead of nyquist specs
v0.0.7        06.22.22        DLF
	corrected spelling of Verifire HD Asphere
v0.0.6        04.12.22        DLF
        changed HD1.2 half nyquist values, added half nyquist values for dynafiz
v0.0.5        04.04.22        DLF
        added instrument type VeriFire HD Asphere
v0.0.4        06.07.21        DLF
        added instrument type VeriFire HD MST
v0.0.3        02.18.21        DLF
        added custom workspace plots
v0.0.2        10.23.20        DLF
        added lat res specs
v0.0.1        03.20.18        DLF
        initial version

---------------------------------------------------------------------
"""
from zygo.core import *
from zygo.units import Units
from zygo import mx, ui
from zygo import instrument
from zygo import masks
from pathlib import Path
import os, sys
import math
from zygo import connectionmanager as cm
import xml.etree.ElementTree

cm.connect()

def calculate_mask_parameters(camera_pixels, lateral_resolution):
    """
    Calculates and returns the center_x, center_y, width, and height based on the camera pixels and lateral resolution.
    
    :param camera_pixels: The total number of pixels for the camera
    :param lateral_resolution: The lateral resolution in millimeters
    :return Tuple (center_x, center_y, width, height)
    """
    # Calculate half of the camera field and artifact radius in pixels
    camera_half_field = camera_pixels / 2
    artifact_radius_pix = 50.8 / lateral_resolution
    
    if artifact_radius_pix < math.sqrt(2) * camera_half_field:
        # Condition 1: the image of artifact does not fill the entire camera
        center_x = camera_half_field - artifact_radius_pix * 0.4
        center_y = camera_half_field + artifact_radius_pix * 0.38
        width = height = (artifact_radius_pix / math.sqrt(2)) * 0.75
    else:
        # Condition 2: the image of artifact fills the entire camera
        center_x = camera_pixels * 0.25
        center_y = camera_pixels * 0.75
        width = height = camera_pixels * 0.3
        
    return center_x, center_y, width, height
    
def create_mask_file(x0=220, y0=712, width=290, height=290):
    """
    Creates a 'mask.masx' file in the home directory with customizable XML content for X0, Y0, Width, and Height.
    
    :param x0: The X0 coordinate for the SquareShape (default: 220)
    :param y0: The Y0 coordinate for the SquareShape (default: 712)
    :param width: The width of the SquareShape (default: 290)
    :paramheight: The height of the SquareShape (default: 290)
    """
    # Get the home directory
    home_dir = Path.home()
    
    # Define the file path for 'mask.masx' in the home directory
    mask_file_path = os.path.join(home_dir, "mask.masx")
    
    # Define the content of the file with dynamic values
    mask_content = f"""<?xml version="1.0" encoding="utf-8"?>
<RegionList>
  <Regions Label="Acquisition">
    <RoiList>
      <ROI>Acquisition,False</ROI>
    </RoiList>
    <Shapes />
  </Regions>
  <Regions Label="Focus Tilt">
    <RoiList>
      <ROI>Acquire,False</ROI>
    </RoiList>
    <Shapes />
  </Regions>
  <Regions Label="Surface">
    <RoiList>
      <ROI>Test,False</ROI>
    </RoiList>
    <Shapes>
      <Shape Type="SquareShape" Filled="True" Rotation="0" X0="{x0}" Y0="{y0}" Width="{width}" Height="{height}" GroupGuid="0">
        <RoiList>
          <ROI>Test</ROI>
        </RoiList>
      </Shape>
    </Shapes>
  </Regions>
  <Regions Label="Surface Finder RoI">
    <RoiList>
      <ROI>SurfaceFinderRoI,False</ROI>
    </RoiList>
    <Shapes />
  </Regions>
  <RegionPeakAlignerList>
    <RegionPeakAlign Label="Surface" AlignmentSelection="Vision" PeakRegionAccumulateOption="false">
      <RoiAlign RoiLabel="Test" AlignOn="false" DeltaX="0" DeltaY="0" DeltaRotation="0">
        <AlignmentInfo />
      </RoiAlign>
    </RegionPeakAlign>
  </RegionPeakAlignerList>
</RegionList>
"""

    # Write the content to the file
    with open(mask_file_path, "w", encoding="utf-8") as file:
        file.write(mask_content)
        
    return mask_file_path

def generate_tolerance_config(instrument, camera_mode, aperture, zoom, has_zoom):
    # magic number 1.5 if there is no zoom
    # the numbers between zooms 1->1.7 = 1.7 and 1->3=2.7 not consistant
    """
    Generate tolerance configuration based on instrument, camera, aperture, and zoom.
    Returns a dictionary of tolerances.
    """
    tolerance_config = {}
    
    # Verifire / VeriFire Instrument Configuration
    if instrument in ['Verifire', 'VeriFire']:
        if camera_mode == '1200 x 1200 @ 160Hz':
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.80, 1.05, Units.Percent),
                    "Vert_LowSF": (0.80, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.50, 1.05, Units.Percent),
                    "Vert_HighSF": (0.50, 1.05, Units.Percent),
                    "Horiz_ITF": (1.89, 5.9, Units.CycPerMilliMeter),
                    "Vert_ITF": (1.89, 5.9, Units.CycPerMilliMeter),
                    "Lateral_Res": (82, 90, Units.MicroMeters)
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.80, 1.05, Units.Percent),
                    "Vert_LowSF": (0.80, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.50, 1.05, Units.Percent),
                    "Vert_HighSF": (0.50, 1.05, Units.Percent),
                    "Horiz_ITF": (1.26, 3.94, Units.CycPerMilliMeter),
                    "Vert_ITF": (1.26, 3.94, Units.CycPerMilliMeter),
                    "Lateral_Res": (124, 136, Units.MicroMeters)
                }
        else:
            ui.click_toolbar_item(('Scripting', 'Open Output'))
            print("Error: Check which camera mode is selected.")
    
    # DynaFiZ Instrument Configuration
    elif instrument == 'DynaFiZ':
        if camera_mode == '1200 x 1200 @ 50Hz':
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.95, 1.05, Units.Percent),
                    "Vert_LowSF": (0.95, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.81, 1.05, Units.Percent),
                    "Vert_HighSF": (0.81, 1.05, Units.Percent),
                    "Horiz_ITF": (3.42, 5.62, Units.CycPerMilliMeter),
                    "Vert_ITF": (3.42, 5.62, Units.CycPerMilliMeter),
                    "Lateral_Res": (85, 93, Units.MicroMeters)
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.95, 1.05, Units.Percent),
                    "Vert_LowSF": (0.95, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.81, 1.05, Units.Percent),
                    "Vert_HighSF": (0.81, 1.05, Units.Percent),
                    "Horiz_ITF": (2.28, 3.74, Units.CycPerMilliMeter),
                    "Vert_ITF": (2.28, 3.74, Units.CycPerMilliMeter),
                    "Lateral_Res": (128, 140, Units.MicroMeters)
                }
        elif camera_mode == '1472 x 1472 @ 50Hz':
            if aperture == 4:
                if has_zoom:
                    if zoom == 3:
                        tolerance_config = {
                            "Horiz_LowSF": (0.92, 1.05, Units.Percent),
                            "Vert_LowSF": (0.92, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.70, 1.05, Units.Percent),
                            "Vert_HighSF": (0.70, 1.05, Units.Percent),
                            "Horiz_ITF": (8.92, 16.84, Units.CycPerMilliMeter),
                            "Vert_ITF": (8.92, 16.84, Units.CycPerMilliMeter),
                            "Lateral_Res": (22, 27, Units.MicroMeters)
                        }
                    elif zoom == 1.7:
                        tolerance_config = {
                            "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                            "Vert_LowSF": (0.94, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.78, 1.05, Units.Percent),
                            "Vert_HighSF": (0.78, 1.05, Units.Percent),
                            "Horiz_ITF": (5.54, 9.72, Units.CycPerMilliMeter),
                            "Vert_ITF": (5.54, 9.72, Units.CycPerMilliMeter),
                            "Lateral_Res": (39, 47, Units.MicroMeters)
                        }
                    elif zoom == 1:
                        tolerance_config = {
                            "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                            "Vert_LowSF": (0.94, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.79, 1.05, Units.Percent),
                            "Vert_HighSF": (0.79, 1.05, Units.Percent),
                            "Horiz_ITF": (3.25, 5.62, Units.CycPerMilliMeter),
                            "Vert_ITF": (3.25, 5.62, Units.CycPerMilliMeter),
                            "Lateral_Res": (69, 77, Units.MicroMeters)
                        }
                else:
                    tolerance_config = {
                        "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                        "Vert_LowSF": (0.94, 1.05, Units.Percent),
                        "Horiz_HighSF": (0.79, 1.05, Units.Percent),
                        "Vert_HighSF": (0.79, 1.05, Units.Percent),
                        "Horiz_ITF": (3.25, 5.62, Units.CycPerMilliMeter),
                        "Vert_ITF": (3.25, 5.62, Units.CycPerMilliMeter),
                        "Lateral_Res": (69, 77, Units.MicroMeters)
                    }
            elif aperture == 6:
                if has_zoom:
                    if zoom == 3:
                        tolerance_config = {
                            "Horiz_LowSF": (0.92, 1.05, Units.Percent),
                            "Vert_LowSF": (0.92, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.70, 1.05, Units.Percent),
                            "Vert_HighSF": (0.70, 1.05, Units.Percent),
                            "Horiz_ITF": (5.95, 11.22, Units.CycPerMilliMeter),
                            "Vert_ITF": (5.95, 11.22, Units.CycPerMilliMeter),
                            "Lateral_Res": (33, 39, Units.MicroMeters)
                        }
                    elif zoom == 1.7:
                        tolerance_config = {
                            "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                            "Vert_LowSF": (0.94, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.78, 1.05, Units.Percent),
                            "Vert_HighSF": (0.78, 1.05, Units.Percent),
                            "Horiz_ITF": (3.69, 6.48, Units.CycPerMilliMeter),
                            "Vert_ITF": (3.69, 6.48, Units.CycPerMilliMeter),
                            "Lateral_Res": (60, 68, Units.MicroMeters)
                        }
                    elif zoom == 1:
                        tolerance_config = {
                            "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                            "Vert_LowSF": (0.94, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.79, 1.05, Units.Percent),
                            "Vert_HighSF": (0.79, 1.05, Units.Percent),
                            "Horiz_ITF": (2.17, 3.74, Units.CycPerMilliMeter),
                            "Vert_ITF": (2.17, 3.74, Units.CycPerMilliMeter),
                            "Lateral_Res": (104, 114, Units.MicroMeters)
                        }
                else:
                    tolerance_config = {
                        "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                        "Vert_LowSF": (0.94, 1.05, Units.Percent),
                        "Horiz_HighSF": (0.79, 1.05, Units.Percent),
                        "Vert_HighSF": (0.79, 1.05, Units.Percent),
                        "Horiz_ITF": (2.17, 3.74, Units.CycPerMilliMeter),
                        "Vert_ITF": (2.17, 3.74, Units.CycPerMilliMeter),
                        "Lateral_Res": (104, 114, Units.MicroMeters)
                    }
        else:
            ui.click_toolbar_item(('Scripting', 'Open Output'))
            print("Error: Check which camera mode is selected.")

    # VerifireHD / VeriFire HD MST / VeriFire HD Asphere Instrument Configuration
    elif instrument in ['VerifireHD', 'VeriFire HD', 'VeriFire HD MST', 'VeriFire HD Asphere']:
        if camera_mode == '1200 x 1200 @ 50Hz':  # VFA
            if aperture == 4:
                if has_zoom:
                    if zoom == 3:
                        tolerance_config = {
                            "Horiz_LowSF": (0.91, 1.05, Units.Percent),
                            "Vert_LowSF": (0.91, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.66, 1.05, Units.Percent),
                            "Vert_HighSF": (0.66, 1.05, Units.Percent),
                            "Horiz_ITF": (7.57, 16.84, Units.CycPerMilliMeter),
                            "Vert_ITF": (7.57, 16.84, Units.CycPerMilliMeter),
                            "Lateral_Res": (28, 31, Units.MicroMeters)
                        }
                    elif zoom == 1.7:
                        tolerance_config = {
                            "Horiz_LowSF": (0.95, 1.05, Units.Percent),
                            "Vert_LowSF": (0.95, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.76, 1.05, Units.Percent),
                            "Vert_HighSF": (0.76, 1.05, Units.Percent),
                            "Horiz_ITF": (5.44, 9.72, Units.CycPerMilliMeter),
                            "Vert_ITF": (5.44, 9.72, Units.CycPerMilliMeter),
                            "Lateral_Res": (49, 56, Units.MicroMeters)
                        }
                    elif zoom == 1:
                        tolerance_config = {
                            "Horiz_LowSF": (0.95, 1.05, Units.Percent),
                            "Vert_LowSF": (0.95, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.81, 1.05, Units.Percent),
                            "Vert_HighSF": (0.81, 1.05, Units.Percent),
                            "Horiz_ITF": (3.42, 5.62, Units.CycPerMilliMeter),
                            "Vert_ITF": (3.42, 5.62, Units.CycPerMilliMeter),
                            "Lateral_Res": (85, 93, Units.MicroMeters)
                        }
                else:
                    tolerance_config = {
                        "Horiz_LowSF": (0.95, 1.05, Units.Percent),
                        "Vert_LowSF": (0.95, 1.05, Units.Percent),
                        "Horiz_HighSF": (0.81, 1.05, Units.Percent),
                        "Vert_HighSF": (0.81, 1.05, Units.Percent),
                        "Horiz_ITF": (3.42, 5.62, Units.CycPerMilliMeter),
                        "Vert_ITF": (3.42, 5.62, Units.CycPerMilliMeter),
                        "Lateral_Res": (85, 93, Units.MicroMeters)
                    }
            elif aperture == 6:
                if has_zoom:
                    if zoom == 3:
                        tolerance_config = {
                            "Horiz_LowSF": (0.91, 1.05, Units.Percent),
                            "Vert_LowSF": (0.91, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.66, 1.05, Units.Percent),
                            "Vert_HighSF": (0.66, 1.05, Units.Percent),
                            "Horiz_ITF": (5.05, 11.22, Units.CycPerMilliMeter),
                            "Vert_ITF": (5.05, 11.22, Units.CycPerMilliMeter),
                            "Lateral_Res": (41, 48, Units.MicroMeters)
                        }
                    elif zoom == 1.7:
                        tolerance_config = {
                            "Horiz_LowSF": (0.95, 1.05, Units.Percent),
                            "Vert_LowSF": (0.95, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.76, 1.05, Units.Percent),
                            "Vert_HighSF": (0.76, 1.05, Units.Percent),
                            "Horiz_ITF": (3.63, 6.48, Units.CycPerMilliMeter),
                            "Vert_ITF": (3.63, 6.48, Units.CycPerMilliMeter),
                            "Lateral_Res": (74, 84, Units.MicroMeters)
                        }
                    elif zoom == 1:
                        tolerance_config = {
                            "Horiz_LowSF": (0.95, 1.05, Units.Percent),
                            "Vert_LowSF": (0.95, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.81, 1.05, Units.Percent),
                            "Vert_HighSF": (0.81, 1.05, Units.Percent),
                            "Horiz_ITF": (2.28, 3.74, Units.CycPerMilliMeter),
                            "Vert_ITF": (2.28, 3.74, Units.CycPerMilliMeter),
                            "Lateral_Res": (128, 140, Units.MicroMeters)
                        }
                else:
                    tolerance_config = {
                        "Horiz_LowSF": (0.95, 1.05, Units.Percent),
                        "Vert_LowSF": (0.95, 1.05, Units.Percent),
                        "Horiz_HighSF": (0.81, 1.05, Units.Percent),
                        "Vert_HighSF": (0.81, 1.05, Units.Percent),
                        "Horiz_ITF": (2.28, 3.74, Units.CycPerMilliMeter),
                        "Vert_ITF": (2.28, 3.74, Units.CycPerMilliMeter),
                        "Lateral_Res": (128, 140, Units.MicroMeters)
                    }
        elif camera_mode == '2304 x 2304 @ 210Hz':  # HD
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.91, 1.05, Units.Percent),
                    "Vert_LowSF": (0.91, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.69, 1.05, Units.Percent),
                    "Vert_HighSF": (0.69, 1.05, Units.Percent),
                    "Horiz_ITF": (5.43, 11.32, Units.CycPerMilliMeter),
                    "Vert_ITF": (5.43, 11.32, Units.CycPerMilliMeter),
                    "Lateral_Res": (44, 48, Units.MicroMeters)
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.91, 1.05, Units.Percent),
                    "Vert_LowSF": (0.91, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.69, 1.05, Units.Percent),
                    "Vert_HighSF": (0.69, 1.05, Units.Percent),
                    "Horiz_ITF": (3.62, 7.54, Units.CycPerMilliMeter),
                    "Vert_ITF": (3.62, 7.54, Units.CycPerMilliMeter),
                    "Lateral_Res": (66, 72, Units.MicroMeters)
                }
        elif camera_mode == '2304 x 2304 @ 60Hz':  # HD MST
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.91, 1.05, Units.Percent),
                    "Vert_LowSF": (0.91, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.69, 1.05, Units.Percent),
                    "Vert_HighSF": (0.69, 1.05, Units.Percent),
                    "Horiz_ITF": (5.43, 11.32, Units.CycPerMilliMeter),
                    "Vert_ITF": (5.43, 11.32, Units.CycPerMilliMeter),
                    "Lateral_Res": (44, 48, Units.MicroMeters)
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.91, 1.05, Units.Percent),
                    "Vert_LowSF": (0.91, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.69, 1.05, Units.Percent),
                    "Vert_HighSF": (0.69, 1.05, Units.Percent),
                    "Horiz_ITF": (3.62, 7.54, Units.CycPerMilliMeter),
                    "Vert_ITF": (3.62, 7.54, Units.CycPerMilliMeter),
                    "Lateral_Res": (66, 72, Units.MicroMeters)
                }
        elif camera_mode == '3392 x 3392 @ 96Hz':  # HDX
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.93, 1.05, Units.Percent),
                    "Vert_LowSF": (0.93, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.71, 1.05, Units.Percent),
                    "Vert_HighSF": (0.71, 1.05, Units.Percent),
                    "Horiz_ITF": (7.96, 16.24, Units.CycPerMilliMeter),
                    "Vert_ITF": (7.96, 16.24, Units.CycPerMilliMeter),
                    "Lateral_Res": (29.5, 32.5, Units.MicroMeters)
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.93, 1.05, Units.Percent),
                    "Vert_LowSF": (0.93, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.71, 1.05, Units.Percent),
                    "Vert_HighSF": (0.71, 1.05, Units.Percent),
                    "Horiz_ITF": (5.31, 10.82, Units.CycPerMilliMeter),
                    "Vert_ITF": (5.31, 10.82, Units.CycPerMilliMeter),
                    "Lateral_Res": (44, 48, Units.MicroMeters)
                }
        elif camera_mode == '3392 x 3392 @ 60Hz':  # HDX MST
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.93, 1.05, Units.Percent),
                    "Vert_LowSF": (0.93, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.71, 1.05, Units.Percent),
                    "Vert_HighSF": (0.71, 1.05, Units.Percent),
                    "Horiz_ITF": (7.96, 16.24, Units.CycPerMilliMeter),
                    "Vert_ITF": (7.96, 16.24, Units.CycPerMilliMeter),
                    "Lateral_Res": (29.5, 32.5, Units.MicroMeters)
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.93, 1.05, Units.Percent),
                    "Vert_LowSF": (0.93, 1.05, Units.Percent),
                    "Horiz_HighSF": (0.71, 1.05, Units.Percent),
                    "Vert_HighSF": (0.71, 1.05, Units.Percent),
                    "Horiz_ITF": (5.31, 10.82, Units.CycPerMilliMeter),
                    "Vert_ITF": (5.31, 10.82, Units.CycPerMilliMeter),
                    "Lateral_Res": (44, 48, Units.MicroMeters)
                }
        elif camera_mode == '1472 x 1472 @ 50Hz':  # MST+
            if aperture == 4:
                if has_zoom:
                    if zoom == 3:
                        tolerance_config = {
                            "Horiz_LowSF": (0.92, 1.05, Units.Percent),
                            "Vert_LowSF": (0.92, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.70, 1.05, Units.Percent),
                            "Vert_HighSF": (0.70, 1.05, Units.Percent),
                            "Horiz_ITF": (8.92, 16.84, Units.CycPerMilliMeter),
                            "Vert_ITF": (8.92, 16.84, Units.CycPerMilliMeter),
                            "Lateral_Res": (22, 27, Units.MicroMeters)
                        }
                    elif zoom == 1.7:
                        tolerance_config = {
                            "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                            "Vert_LowSF": (0.94, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.78, 1.05, Units.Percent),
                            "Vert_HighSF": (0.78, 1.05, Units.Percent),
                            "Horiz_ITF": (5.54, 9.72, Units.CycPerMilliMeter),
                            "Vert_ITF": (5.54, 9.72, Units.CycPerMilliMeter),
                            "Lateral_Res": (39, 47, Units.MicroMeters)
                        }
                    elif zoom == 1:
                        tolerance_config = {
                            "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                            "Vert_LowSF": (0.94, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.79, 1.05, Units.Percent),
                            "Vert_HighSF": (0.79, 1.05, Units.Percent),
                            "Horiz_ITF": (3.25, 5.62, Units.CycPerMilliMeter),
                            "Vert_ITF": (3.25, 5.62, Units.CycPerMilliMeter),
                            "Lateral_Res": (69, 77, Units.MicroMeters)
                        }
                else:
                    tolerance_config = {
                        "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                        "Vert_LowSF": (0.94, 1.05, Units.Percent),
                        "Horiz_HighSF": (0.79, 1.05, Units.Percent),
                        "Vert_HighSF": (0.79, 1.05, Units.Percent),
                        "Horiz_ITF": (3.25, 5.62, Units.CycPerMilliMeter),
                        "Vert_ITF": (3.25, 5.62, Units.CycPerMilliMeter),
                        "Lateral_Res": (69, 77, Units.MicroMeters)
                    }
            elif aperture == 6:
                if has_zoom:
                    if zoom == 3:
                        tolerance_config = {
                            "Horiz_LowSF": (0.92, 1.05, Units.Percent),
                            "Vert_LowSF": (0.92, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.70, 1.05, Units.Percent),
                            "Vert_HighSF": (0.70, 1.05, Units.Percent),
                            "Horiz_ITF": (5.95, 11.22, Units.CycPerMilliMeter),
                            "Vert_ITF": (5.95, 11.22, Units.CycPerMilliMeter),
                            "Lateral_Res": (33, 39, Units.MicroMeters)
                        }
                    elif zoom == 1.7:
                        tolerance_config = {
                            "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                            "Vert_LowSF": (0.94, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.78, 1.05, Units.Percent),
                            "Vert_HighSF": (0.78, 1.05, Units.Percent),
                            "Horiz_ITF": (3.69, 6.48, Units.CycPerMilliMeter),
                            "Vert_ITF": (3.69, 6.48, Units.CycPerMilliMeter),
                            "Lateral_Res": (60, 69, Units.MicroMeters)
                        }
                    elif zoom == 1:
                        tolerance_config = {
                            "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                            "Vert_LowSF": (0.94, 1.05, Units.Percent),
                            "Horiz_HighSF": (0.79, 1.05, Units.Percent),
                            "Vert_HighSF": (0.79, 1.05, Units.Percent),
                            "Horiz_ITF": (2.17, 3.74, Units.CycPerMilliMeter),
                            "Vert_ITF": (2.17, 3.74, Units.CycPerMilliMeter),
                            "Lateral_Res": (104, 114, Units.MicroMeters)
                        }
                else:
                    tolerance_config = {
                        "Horiz_LowSF": (0.94, 1.05, Units.Percent),
                        "Vert_LowSF": (0.94, 1.05, Units.Percent),
                        "Horiz_HighSF": (0.79, 1.05, Units.Percent),
                        "Vert_HighSF": (0.79, 1.05, Units.Percent),
                        "Horiz_ITF": (2.17, 3.74, Units.CycPerMilliMeter),
                        "Vert_ITF": (2.17, 3.74, Units.CycPerMilliMeter),
                        "Lateral_Res": (104, 114, Units.MicroMeters)
                    }
        else:
            ui.click_toolbar_item(('Scripting', 'Open Output'))
            print("Error: Check which camera mode is selected.")            

    # Qualifire HD Instrument Configuration
    elif instrument == 'Qualifire HD':
        if camera_mode == '1280 x 1280 @ 130Hz':  # 1.2k
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.935, 1.05, Units.Percent), #0.94
                    "Vert_LowSF": (0.935, 1.05, Units.Percent), #0.94
                    "Horiz_HighSF": (0.785, 1.05, Units.Percent), #0.79
                    "Vert_HighSF": (0.785, 1.05, Units.Percent), #0.79
                    "Horiz_ITF": (3.425, 5.9, Units.CycPerMilliMeter), #3.43
                    "Vert_ITF": (3.425, 5.9, Units.CycPerMilliMeter), #3.43
                    "Lateral_Res": (80.9, 88.4, Units.MicroMeters)
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.935, 1.05, Units.Percent), #0.94
                    "Vert_LowSF": (0.935, 1.05, Units.Percent), #0.94
                    "Horiz_HighSF": (0.785, 1.05, Units.Percent), #0.79
                    "Vert_HighSF": (0.785, 1.05, Units.Percent), #0.79
                    "Horiz_ITF": (2.275, 3.94, Units.CycPerMilliMeter), #2.28
                    "Vert_ITF": (2.275, 3.94, Units.CycPerMilliMeter), #2.28
                    "Lateral_Res": (121.4, 131.6, Units.MicroMeters)
                }
        elif camera_mode == '2480 x 2480 @ 175Hz':  # 2.4k
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.905, 1.05, Units.Percent), #0.91
                    "Vert_LowSF": (0.905, 1.05, Units.Percent), #0.91
                    "Horiz_HighSF": (0.685, 1.05, Units.Percent), #0.69
                    "Vert_HighSF": (0.685, 1.05, Units.Percent), #0.69
                    "Horiz_ITF": (5.665, 11.82, Units.CycPerMilliMeter), #5.67
                    "Vert_ITF": (5.665, 11.82, Units.CycPerMilliMeter), #5.67
                    "Lateral_Res": (40.1, 44.6, Units.MicroMeters)
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.905, 1.05, Units.Percent), #0.91
                    "Vert_LowSF": (0.905, 1.05, Units.Percent), #0.91
                    "Horiz_HighSF": (0.685, 1.05, Units.Percent), #0.69
                    "Vert_HighSF": (0.685, 1.05, Units.Percent), #0.69
                    "Horiz_ITF": (3.775, 7.88, Units.CycPerMilliMeter), #3.78
                    "Vert_ITF": (3.775, 7.88, Units.CycPerMilliMeter), #3.78
                    "Lateral_Res": (60.6, 65.9, Units.MicroMeters)
                }
        elif camera_mode == '1228 x 1228 @ 75Hz (1,1)':  # 1.2k+
            if aperture == 4:
                if has_zoom:
                    if zoom == 3:
                        tolerance_config = {
                            "Horiz_LowSF": (0.915, 1.05, Units.Percent), #0.92
                            "Vert_LowSF": (0.915, 1.05, Units.Percent), #0.92
                            "Horiz_HighSF": (0.695, 1.05, Units.Percent), #0.70
                            "Vert_HighSF": (0.695, 1.05, Units.Percent), #0.70
                            "Horiz_ITF": (7.965, 17.72, Units.CycPerMilliMeter), #7.97
                            "Vert_ITF": (7.965, 17.72, Units.CycPerMilliMeter), #7.97
                            "Lateral_Res": (26.0, 30.4, Units.MicroMeters)
                        }
                    elif zoom == 1.5:
                        tolerance_config = {
                            "Horiz_LowSF": (0.935, 1.05, Units.Percent), #0.94
                            "Vert_LowSF": (0.935, 1.05, Units.Percent), #0.94
                            "Horiz_HighSF": (0.775, 1.05, Units.Percent), #0.78
                            "Vert_HighSF": (0.775, 1.05, Units.Percent), #0.78
                            "Horiz_ITF": (5.665, 8.86, Units.CycPerMilliMeter), #5.67
                            "Vert_ITF": (5.665, 8.86, Units.CycPerMilliMeter), #5.67
                            "Lateral_Res": (54.1, 58.7, Units.MicroMeters)
                        }
                    elif zoom == 1:
                        tolerance_config = {
                            "Horiz_LowSF": (0.935, 1.05, Units.Percent), #0.94
                            "Vert_LowSF": (0.935, 1.05, Units.Percent), #0.94
                            "Horiz_HighSF": (0.785, 1.05, Units.Percent), #0.79
                            "Vert_HighSF": (0.785, 1.05, Units.Percent), #0.79
                            "Horiz_ITF": (4.365, 5.9, Units.CycPerMilliMeter), #4.37
                            "Vert_ITF": (4.365, 5.9, Units.CycPerMilliMeter), #4.37
                            "Lateral_Res": (82.1, 87.1, Units.MicroMeters)
                        }
                else:
                    tolerance_config = {
                        "Horiz_LowSF": (0.935, 1.05, Units.Percent), #0.94
                        "Vert_LowSF": (0.935, 1.05, Units.Percent), #0.94
                        "Horiz_HighSF": (0.785, 1.05, Units.Percent), #0.79
                        "Vert_HighSF": (0.785, 1.05, Units.Percent), #0.79
                        "Horiz_ITF": (4.365, 5.9, Units.CycPerMilliMeter), #4.37
                        "Vert_ITF": (4.365, 5.9, Units.CycPerMilliMeter), #4.37
                        "Lateral_Res": (82.1, 87.1, Units.MicroMeters)
                    }
            elif aperture == 6:
                if has_zoom:
                    if zoom == 3:
                        tolerance_config = {
                            "Horiz_LowSF": (0.915, 1.05, Units.Percent), #0.92
                            "Vert_LowSF": (0.915, 1.05, Units.Percent), #0.92
                            "Horiz_HighSF": (0.695, 1.05, Units.Percent), #0.70
                            "Vert_HighSF": (0.695, 1.05, Units.Percent), #0.70
                            "Horiz_ITF": (5.785, 11.82, Units.CycPerMilliMeter), #5.79
                            "Vert_ITF": (5.785, 11.82, Units.CycPerMilliMeter), #5.79
                            "Lateral_Res": (39.7, 44.5, Units.MicroMeters)
                        }
                    elif zoom == 1.5:
                        tolerance_config = {
                            "Horiz_LowSF": (0.935, 1.05, Units.Percent), #0.94
                            "Vert_LowSF": (0.935, 1.05, Units.Percent), #0.94
                            "Horiz_HighSF": (0.775, 1.05, Units.Percent), #0.78
                            "Vert_HighSF": (0.775, 1.05, Units.Percent), #0.78
                            "Horiz_ITF": (4.305, 5.9, Units.CycPerMilliMeter), #4.31
                            "Vert_ITF": (4.305, 5.9, Units.CycPerMilliMeter), #4.31
                            "Lateral_Res": (83.5, 87.1, Units.MicroMeters)
                        }
                    elif zoom == 1:
                        tolerance_config = {
                            "Horiz_LowSF": (0.935, 1.05, Units.Percent), #0.94
                            "Vert_LowSF": (0.935, 1.05, Units.Percent), #0.94
                            "Horiz_HighSF": (0.785, 1.05, Units.Percent), #0.79
                            "Vert_HighSF": (0.785, 1.05, Units.Percent), #0.79
                            "Horiz_ITF": (3.225, 3.94, Units.CycPerMilliMeter), #3.23
                            "Vert_ITF": (3.225, 3.94, Units.CycPerMilliMeter), #3.23
                            "Lateral_Res": (123.2, 129.6, Units.MicroMeters)
                        }
                else:
                    tolerance_config = {
                        "Horiz_LowSF": (0.935, 1.05, Units.Percent), #0.94
                        "Vert_LowSF": (0.935, 1.05, Units.Percent), #0.94
                        "Horiz_HighSF": (0.785, 1.05, Units.Percent), #0.79
                        "Vert_HighSF": (0.785, 1.05, Units.Percent), #0.79
                        "Horiz_ITF": (3.225, 3.94, Units.CycPerMilliMeter), #3.23
                        "Vert_ITF": (3.225, 3.94, Units.CycPerMilliMeter), #3.23
                        "Lateral_Res": (123.2, 129.6, Units.MicroMeters)
                    }
        elif camera_mode in ['3392 x 3392 @ 96Hz' , '3392 x 3392 @ 75Hz']:  # 3.3k
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.925, 1.05, Units.Percent), #0.93
                    "Vert_LowSF": (0.925, 1.05, Units.Percent), #0.93
                    "Horiz_HighSF": (0.705, 1.05, Units.Percent), #0.71
                    "Vert_HighSF": (0.705, 1.05, Units.Percent), #0.71
                    "Horiz_ITF": (7.955, 16.24, Units.CycPerMilliMeter), #7.96
                    "Vert_ITF": (7.955, 16.24, Units.CycPerMilliMeter), #7.96
                    "Lateral_Res": (28.5, 33.1, Units.MicroMeters)  # not tested
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.925, 1.05, Units.Percent), #0.93
                    "Vert_LowSF": (0.925, 1.05, Units.Percent), #0.93
                    "Horiz_HighSF": (0.705, 1.05, Units.Percent), #0.71
                    "Vert_HighSF": (0.705, 1.05, Units.Percent), #0.71
                    "Horiz_ITF": (5.305, 10.82, Units.CycPerMilliMeter), #5.31
                    "Vert_ITF": (5.305, 10.82, Units.CycPerMilliMeter), #5.31
                    "Lateral_Res": (43.4, 48.5, Units.MicroMeters)  # not tested
                }
        else:
            ui.click_toolbar_item(('Scripting', 'Open Output'))
            print("Error: Check which camera mode is selected.")
            
    # Qualifire Instrument Configuration
    elif instrument == 'Qualifire':
        if camera_mode == '1200 x 1200 @ 160Hz':  # Incoherent
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.795, 1.05, Units.Percent), #0.80
                    "Vert_LowSF": (0.795, 1.05, Units.Percent), #0.80
                    "Horiz_HighSF": (0.495, 1.05, Units.Percent), #0.50
                    "Vert_HighSF": (0.495, 1.05, Units.Percent), #0.50
                    "Horiz_ITF": (1.885, 5.9, Units.CycPerMilliMeter), #1.89
                    "Vert_ITF": (1.885, 5.9, Units.CycPerMilliMeter), #1.89
                    "Lateral_Res": (82.6, 88.4, Units.MicroMeters)  # not tested
                }
            elif aperture == 6:
                tolerance_config = {
                    "Horiz_LowSF": (0.795, 1.05, Units.Percent), #0.80
                    "Vert_LowSF": (0.795, 1.05, Units.Percent), #0.80
                    "Horiz_HighSF": (0.495, 1.05, Units.Percent), #0.50
                    "Vert_HighSF": (0.495, 1.05, Units.Percent), #0.50
                    "Horiz_ITF": (1.255, 3.94, Units.CycPerMilliMeter), #1.26
                    "Vert_ITF": (1.255, 3.94, Units.CycPerMilliMeter), #1.26
                    "Lateral_Res": (125.0, 131.6, Units.MicroMeters)
                }
        else:
            ui.click_toolbar_item(('Scripting', 'Open Output'))
            print("Error: Check which camera mode is selected.")                
    
    # Ibex Instrument Configuration
    elif instrument in ['VeriFire SST', 'Qualifire 2.3']:
        if camera_mode == '2304 x 2304 @ 210Hz':
            if aperture == 4:
                tolerance_config = {
                    "Horiz_LowSF": (0.905, 1.05, Units.Percent), #0.91
                    "Vert_LowSF": (0.905, 1.05, Units.Percent), #0.91
                    "Horiz_HighSF": (0.685, 1.05, Units.Percent), #0.69
                    "Vert_HighSF": (0.685, 1.05, Units.Percent), #0.69
                    "Horiz_ITF": (5.425, 11.32, Units.CycPerMilliMeter), #5.43
                    "Vert_ITF": (5.425, 11.32, Units.CycPerMilliMeter), #5.43
                    "Lateral_Res": (44, 48, Units.MicroMeters)
                }
        else:
            ui.click_toolbar_item(('Scripting', 'Open Output'))
            print("Error: Check which camera mode is selected.") 
    
    # Unknown Instrument Configuration
    else:
        ui.click_toolbar_item(('Scripting','Open Output'))
        print("Error: Tolerances are not defined for this instrument.  Set tolerances manually. Instrument type: {}".format(instrument))
    
    return tolerance_config

def save_and_insert_image(plot_path, image_path, image_filename):
    """
    Saves the plot at plot_path as an image and inserts it into the report at image_path.
    """
    try:
        PlotControl = ui.get_control(plot_path)
    except ZygoError as ze:
        ui.click_toolbar_item(('Scripting','Open Output'))
        sys.exit("Error: ITF Data needs to be measured or loaded first.")
        
    PlotControl.save_image(image_filename)
    ImageControl = ui.get_control(image_path)
    ui.set_image_grid(ImageControl, image_filename)

def perform_surface_processing():
    """
    Performs surface processing, including removing tilt and fitting polynomial surfaces.
    """
    M = masks.Masks()
    
    # Open surface processing UI and configure the fit/remove steps
    ui.get_tab("Measurement").get_group("Measurement").get_container("Surface Processing").show()
    
    FitRemovePath = ("Analysis", "Surface Data Processing", "Fit Remove (1)")
    FitRemoveUserPath = ("Analysis", "Surface Data Processing", "User Remove (1)")
    mx.set_sequence_step_status(FitRemovePath, True)
    mx.set_sequence_step_status(FitRemoveUserPath, False)
    
    # Configure Polynomial fitting
    FitRemovePolyPath = ("Analysis", "Surface Data Processing", "Fit Remove (1)", "Polynomial")
    FitRemoveOrderPath = ("Analysis", "Surface Data Processing", "Fit Remove (1)", "Cartesian Order")
    mx.set_control_string(FitRemovePolyPath, "Cartesian")
    mx.set_control_string(FitRemoveOrderPath, "Plane")
    
    # Perform analysis and get fit values
    mx.analyze()
    FitOffsetPath = ("Analysis", "Surface Data Processing", "Fit Remove (1)", "Cartesian", "Fit and Remove", "Fit Offset")
    FitXPath = ("Analysis", "Surface Data Processing", "Fit Remove (1)", "Cartesian", "Fit and Remove", "Fit X")
    FitYPath = ("Analysis", "Surface Data Processing", "Fit Remove (1)", "Cartesian", "Fit and Remove", "Fit Y")
    
    FitOffsetValue = mx.get_number(FitOffsetPath, Units.NanoMeters)
    FitXValue = mx.get_number(FitXPath, Units.NanoMeters)
    FitYValue = mx.get_number(FitYPath, Units.NanoMeters)
    
    # Switch to user-defined fit and apply the previous values
    mx.set_sequence_step_status(FitRemovePath, False)
    mx.set_sequence_step_status(FitRemoveUserPath, True)
    
    FitRemoveUserPolyPath = ("Analysis", "Surface Data Processing", "User Remove (1)", "Polynomial")
    FitRemoveUserOrderPath = ("Analysis", "Surface Data Processing", "User Remove (1)", "Cartesian Order")
    mx.set_control_string(FitRemoveUserPolyPath, "Cartesian")
    mx.set_control_string(FitRemoveUserOrderPath, "Plane")
    
    FitOffsetUserPath = ("Analysis", "Surface Data Processing", "User Remove (1)", "Cartesian Coef Offset")
    FitXUserPath = ("Analysis", "Surface Data Processing", "User Remove (1)", "Cartesian Coef X")
    FitYUserPath = ("Analysis", "Surface Data Processing", "User Remove (1)", "Cartesian Coef Y")
    
    mx.set_control_number(FitOffsetUserPath, FitOffsetValue, Units.NanoMeters)
    mx.set_control_number(FitXUserPath, FitXValue, Units.NanoMeters)
    mx.set_control_number(FitYUserPath, FitYValue, Units.NanoMeters)
    
    # Clean up and close the surface processing table
    ui.get_tab("Measurement").get_group("Measurement").get_container("Surface Processing").close()
    M.clear()

def handle_zoom():
    try:
        curZoom = instrument.get_zoom()
    except Exception as e:
        print(f'Most likely this instrument does not have zooms, this is the error that occured\n{e}')
        return 1
    
    try:
        instrument.set_zoom(1.0)
    except:
        ui.show_dialog("Please set zoom to minimum zoom.", ui.DialogMode.message_ok)
    return 3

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
    return data[0]

def main():
    """
    Main function to run the script.
    This function will gather necessary configurations, set tolerances, populate report images, process surface data, and display results.
    """

    zooms = [1,1.5,3]
    zoomToMeasure = handle_zoom()
    SN = instrument.get_system_serial_number()
    if SN[-6] == '1': 
        # if this is true the system is an incoherant so we would want to only measure once
        zoomToMeasure = 1
    elif zoomToMeasure>1:
        # if we are in here we know the insturment can have zooms but it doe snot need to 
        # if we do not get in here there is no point in setting the zoom since the machine does now have zooms
        instrument.set_zoom(1.0)

    # here we would do the lateral calibartion 101.6 since the ITF is always 4 inch
    instrument.auto_light_level()
    instrument.measure()
    size_x = ("Analysis", "Surface", "Size X")
    lat_cal = (float(101.6) / mx.get_result_number(size_x, unit=Units.Pixels))*1000 # in micrometers
    instrument.set_cam_res(lat_cal, Units.MicroMeters)
    # check spacital sampling against specific system type
    # we are going to check the lat_cal value 
    # make dictioaries units for dict are micrometers
    Lat_cal_bounds = {'4" Verifire USB3':[82,90],'6" Verifire USB3':[124,136],
                      
                    '4" Verifire HD 1.2K':[85,93],'6" Verifire HD 1.2K':[128,140],
                    '4" Verifire HD 2.3K':[44,48],'6" Verifire HD 2.3K':[66,72],
                    '4" Verifire HDX':[29.5,32.5],'6" Verifire HDX':[44,48],'4" DynaFiz 1.4K':[69-77],
                    '6" DynaFiz 1.4K':[104,114],'4" Qualifire 1.2K':[80.9,88.4],'6" Qualifire 1.2K':[121.4,131.6],
                    '4" Qualifire 2.4K':[40.1,44.6],'6" Qualifire 2.4K':[60.6,65.9],'4" Qualifire 1.2K+ 1z':[82.1,87.1],
                    '4" Qualifire 1.2K+ 1.5z':[54.1,58.7],'4" Qualifire 1.2K+ 3z':[26.0,30.4],'6" Qualifire 1.2K+ 1z':[123.2,129.6],
                    '6" Qualifire 1.2K+ 1.5z':[81.5,87.1],'6" Qualifire 1.2K+ 3z':[39.7,44.5],'4" Qualifire 3.3K':[28.5,33.1],
                    '6" Qualifire 3.3K':[43.4,48.5],'4" Qualifire Incoherent':[82.6,88.4],'6" Qualifire Incoherent':[125.0,131.6]}
    
    # we need the system type to be able to access te ditonaty values
    systype = getSystype()

    # setting camera mode based on system type
    # TODO
    # need to add all system types and cemera modes
    camera_modes = {
            '4" Verifire USB3' : "1200 x 1200 @ 160Hz", '6" Verifire USB3': "1200 x 1200 @ 160Hz",
            '4" Qualifire Incoherent':"1200 x 1200 @ 160Hz",'6" Qualifire Incoherent':"1200 x 1200 @ 160Hz",
            '4" Qualifire 1.2K': "1280 x 1280 @ 130Hz", '6" Qualifire 1.2K': "1280 x 1280 @ 130Hz", '4" Verifire HD 1.2K': "1280 x 1280 @ 130Hz", '6" Verifire HD 1.2K': "1280 x 1280 @ 130Hz",
            '4" Verifire HD 2.3K':'2304 x 2304 @ 210Hz', '6" Verifire HD 2.3K':'2304 x 2304 @ 210Hz',
            '4" Qualifire 2.4K':"2480 x 2480 @ 175Hz",'6" Qualifire 2.4K':"2480 x 2480 @ 175Hz",
            '4" Qualifire 1.2K+ 1z':"1228 x 1228 @ 75Hz (1,1)",'4" Qualifire 1.2K+ 1.5z':"1228 x 1228 @ 75Hz (1,1)",
            '4" Qualifire 1.2K+ 3z':"1228 x 1228 @ 75Hz (1,1)",'6" Qualifire 1.2K+ 1z':"1228 x 1228 @ 75Hz (1,1)",
            '6" Qualifire 1.2K+ 1.5z':"1228 x 1228 @ 75Hz (1,1)",'6" Qualifire 1.2K+ 3z': "1228 x 1228 @ 75Hz (1,1)",
            '4" Qualifire 3.3K': "3392 x 3392 @ 96Hz",'6" Qualifire 3.3K': "3392 x 3392 @ 96Hz",

            'HD': "2304 x 2304 @ 210Hz",
            
            '4" Verifire HDX': "3392 x 3392 @ 96Hz", '6" Verifire HDX':"3392 x 3392 @ 96Hz",
            '4" DynaFiz 1.4K': "1472 x 1472 @ 50Hz", '6" DynaFiz 1.4K': "1472 x 1472 @ 50Hz",
        }
    mx.set_control_string(("Instrument", "Measurement Setup", "Camera Mode"), camera_modes[systype])

    if Lat_cal_bounds[systype][0] <= lat_cal and lat_cal <= Lat_cal_bounds[systype][1]:
        # calibartion is in our specs we are good 
        pass
    else:
        # need to tell use that calibartion is not in our specs
        ui.show_dialog('LATERAL CALIBRATION DID NOT PASS SPECS, CALL ENGINEERING', ui.DialogMode.error_ok)
        return
    
    shutPath = "Instrument", "Measurement Setup", "Shutter Speed"
    mx.set_control_number(shutPath,100,Units.Percent)
    instrument.auto_light_level()
    instrument.measure()
    if systype[0] == '4':
        center = 76.2
    elif systype[0] == '6':
        center = 50.8
    max = center+2
    min = center-2
    xcent = mx.get_result_number(("Analysis", "Surface", "Centroid X"), unit= Units.MilliMeters)
    ycent = mx.get_result_number(("Analysis", "Surface", "Centroid Y"), unit= Units.MilliMeters)
    xIsCentered = float(xcent)<max and float(xcent)>min
    yIsCentered = float(ycent)<max and float(ycent)>min
    if xIsCentered and yIsCentered:pass
    else: 
        ui.show_dialog('RF is not centered well enough, recenter now and restart test.', ui.DialogMode.error_ok)
        return
    
    # now need to make sure the correct Zernike are clicked
    trueZ = ["Zernike Remove 0 0", 
             "Zernike Remove 1 1", "Zernike Remove 1 -1"]
    for path in trueZ:
        mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", path), True)
    falseZ = ["Zernike Remove 2 0","Zernike Remove 2 2","Zernike Remove 2 -2",
              "Zernike Remove 3 1","Zernike Remove 3 -1","Zernike Remove 4 0"]
              #temporary fix getting an error because in the 4th dimension we do not have the zernikes below so if we try to set them it gets mad
              #,"Zernike Remove 3 3","Zernike Remove 3 -3","Zernike Remove 4 2","Zernike Remove 4 -2","Zernike Remove 4 4","Zernike Remove 4 -4","Zernike Remove 5 1",
              # "Zernike Remove 5 -1","Zernike Remove 5 3","Zernike Remove 5 -3","Zernike Remove 5 5","Zernike Remove 5 -5","Zernike Remove 6 0","Zernike Remove 6 2",
              # "Zernike Remove 6 -2","Zernike Remove 6 4","Zernike Remove 6 -4","Zernike Remove 7 1","Zernike Remove 7 -1","Zernike Remove 7 3","Zernike Remove 7 -3",
              # "Zernike Remove 8 0","Zernike Remove 8 2","Zernike Remove 8 -2","Zernike Remove 9 1","Zernike Remove 9 -1","Zernike Remove 10 0","Zernike Remove 12 0"]
    for path in falseZ:
        mx.set_control_bool(("Analysis", "Surface Data Processing", "Fit Remove (1)", path), False)

    # pablo wrote
    Trace_Length = "Analysis", "ITF", "Trace Length Selection"
    ITF_On = "Analysis", "ITF", "ITF On"
    Focus_Method = "Analysis", "ITF", "Focus Method"
    Nominal_Step_Height = "Analysis", "ITF", "Artifact Nominal Step Height"
    Artifact_Type = "Analysis", "ITF", "Artifact Type"
    TL = "64 Pixels"
    FM = "Best"
    NSH = "30.000"
    AT = "Steps Only"
    mx.set_control_string(Trace_Length, TL)
    mx.set_control_string(Focus_Method, FM)
    mx.set_control_number(Nominal_Step_Height, NSH, Units.NanoMeters)
    mx.set_control_string(Artifact_Type, AT)
    mx.set_control_string(ITF_On, True)

    # we need the numbers to have been populated to see if they work, does that mean we should measure again?at least analyize again
    mx.analyze()

    # check Horizontal and vertical step height to be between 27<x<33
    hStep = mx.get_result_number(("Analysis", "ITF", "Horizontal Step Height"), Units.NanoMeters)
    vStep = mx.get_result_number(("Analysis", "ITF", "Vertical Step Height"), Units.NanoMeters)
    if 27 < hStep and hStep < 33 and 27 < vStep and vStep < 33:
        # this is good we are in the range
        pass
    else:
        # need to tell use that step sizes are not in range 
        ui.show_dialog('STEP SIZES DID NOT PASS SPECS, CALL ENGINEERING', ui.DialogMode.error_ok)
        return
    
    # check distance to best focus to be in the bonds specific to the machine
    bestFocusDict = {'4" Qualifire 1.2K':21,'6" Qualifire 1.2K':48,'4" Qualifire 2.4K':5,
                     '6" Qualifire 2.4K':12,'4" Qualifire 1.2K+ 1x zoom':22,'4" Qualifire 1.2K+ 1.5x zoom':10,
                     '4" Qualifire 1.2K+ 3x zoom':2,'6" Qualifire 1.2K+ 1x zoom':51,'6" Qualifire 1.2K+ 1.5x zoom':23,
                     '6" Qualifire 1.2K+ 3x zoom':5,'4" Qualifire 3.3K':3,'6" Qualifire 3.3K':6,'4" Qualifire Incoherent':31,'6" Qualifire Incoherent':69}
    
    bFocusRealDist = mx.get_result_number(("Analysis", "ITF", "Best Focus"), Units.MilliMeters)
    if bFocusRealDist < bestFocusDict[systype]:
        # this is good we want to pass
        pass
    else:
        # not good we want to say it failed
        ui.show_dialog('NOT CLOSE ENOUGH TO BEST FOCUS, RE-NULL CAVITY', ui.DialogMode.error_ok)
        return

    for zoom in range(zoomToMeasure):
        # first thing to do it measure at new zoom
        # measure
        if zoomToMeasure>1:
            instrument.set_zoom(zooms[zoom-1])
        instrument.measure()

        # get details about instrument type, camera mode, and zoom from data file
        """
        Fetches the current instrument parameters from the data file.
        Returns:
            - instrument type (str)
            - camera mode (str)
            - zoom level (float)

        """
        instrument_path = ("System", "Info", "System Type")
        camera_mode_path = ("Instrument", "Measurement Setup", "Camera Mode")
        zoom_path = ("Instrument", "Measurement Setup", "Zoom") # Does seem to have issues with some data sets (Dynafiz with turret)
        magnification_path = ("Analysis", "ITF", "Magnification") # Same as encoded_zoom_path, but will work only if ITF turned on
        encoded_zoom_path = ("Instrument", "Encoded Zoom", "Magnification")
        instrument_type = mx.get_attribute_string(instrument_path)
        camera_mode = mx.get_attribute_string(camera_mode_path)

        # we no longer want to get the zoom from Mx we want to set it ourseleves
        currZoom = zooms[zoomToMeasure]

        if zoomToMeasure>1:
            has_zoom = True
        else:
            has_zoom = False

        print(f"Instrument Type: {instrument_type}")
        print(f"Camera Mode: {camera_mode}")
        print(f"Instrument has zoom: {has_zoom}")
        print(f"Zoom: {currZoom}")

        camera_pixels = int(camera_mode.split(' ')[0])
        lat_res = instrument.get_cam_res(Units.MilliMeters)

        aperture = int(SN[-7]) # gets apeture size from serial number

        # Generate tolerance configuration based on the system details
        tolerance_config = generate_tolerance_config(instrument_type, camera_mode, aperture, currZoom, has_zoom)

        # Apply tolerances
        """
        Applies the tolerance values from the given configuration.

        :param tolerance_config: Dictionary containing tolerance values for various metrics like Horiz_LowSF, Vert_LowSF, etc.
        """
        # Horizontal Low Spatial Frequency
        Horiz_LowSF = ("Analysis", "ITF", "Horizontal ITF at Quarter OLF")
        mx.set_tolerance(Horiz_LowSF, True, tolerance_config["Horiz_LowSF"][0], tolerance_config["Horiz_LowSF"][1], tolerance_config["Horiz_LowSF"][2])

        # Vertical Low Spatial Frequency
        Vert_LowSF = ("Analysis", "ITF", "Vertical ITF at Quarter OLF")
        mx.set_tolerance(Vert_LowSF, True, tolerance_config["Vert_LowSF"][0], tolerance_config["Vert_LowSF"][1], tolerance_config["Vert_LowSF"][2])

        # Horizontal High Spatial Frequency
        Horiz_HighSF = ("Analysis", "ITF", "Horizontal ITF at Half OLF")
        mx.set_tolerance(Horiz_HighSF, True, tolerance_config["Horiz_HighSF"][0], tolerance_config["Horiz_HighSF"][1], tolerance_config["Horiz_HighSF"][2])

        # Vertical High Spatial Frequency
        Vert_HighSF = ("Analysis", "ITF", "Vertical ITF at Half OLF")
        mx.set_tolerance(Vert_HighSF, True, tolerance_config["Vert_HighSF"][0], tolerance_config["Vert_HighSF"][1], tolerance_config["Vert_HighSF"][2])

        # Horizontal ITF
        Horiz_ITF = ("Analysis", "ITF", "Spatial Frequency @ Horizontal 70% ITF")
        mx.set_tolerance(Horiz_ITF, True, tolerance_config["Horiz_ITF"][0], tolerance_config["Horiz_ITF"][1], tolerance_config["Horiz_ITF"][2])

        # Vertical ITF
        Vert_ITF = ("Analysis", "ITF", "Spatial Frequency @ Vertical 70% ITF")
        mx.set_tolerance(Vert_ITF, True, tolerance_config["Vert_ITF"][0], tolerance_config["Vert_ITF"][1], tolerance_config["Vert_ITF"][2])

        # Lateral Resolution (conditionally applied based on the zoom)
        if "Lateral_Res" in tolerance_config:
            Lateral_Res = ("Analysis", "ITF", "Lateral Resolution")
            mx.set_tolerance(Lateral_Res, True, tolerance_config["Lateral_Res"][0], tolerance_config["Lateral_Res"][1], tolerance_config["Lateral_Res"][2])

        # Start of ITF processing steps
        ui.get_tab("Measurement").get_group("Acceptance Test").get_container("ITF Test").show()

        # create a mask file locally
        center_x, center_y, width, height = calculate_mask_parameters(camera_pixels, lat_res)
        mask_file_path = create_mask_file(center_x - width / 2, center_y - height / 2, width, height)
        ms = masks.Masks()

        # load the mask created in the previous steps
        ms.load(mask_file_path)
        mx.analyze()  # Perform analysis before report
        ui.get_tab("Measurement").get_group("Custom").get_container("ITF Report").show()

        # Populate report images
        """
        Saves and inserts Horizontal and Vertical ITF images into the report.
        """
        HomeDir = str(Path.home())
        image_filename = HomeDir + r"\testimage.jpg"

        # Save and insert horizontal ITF plot
        PlotPath = ("Measurement", "Acceptance Test", "ITF Test", "ITF Tool Panel", "Horizontal ITF")
        ImagePath = ("Measurement", "Custom", "ITF Report", "Image_Horizontal")
        save_and_insert_image(PlotPath, ImagePath, image_filename)

        # Save and insert vertical ITF plot
        PlotPath = ("Measurement", "Acceptance Test", "ITF Test", "ITF Tool Panel", "Vertical ITF")
        ImagePath = ("Measurement", "Custom", "ITF Report", "Image_Vertical")
        save_and_insert_image(PlotPath, ImagePath, image_filename)

        # Clean up temporary image file
        os.remove(image_filename)
        ui.get_tab("Measurement").get_group("Custom").get_container("ITF Report").show()

        # Set ITF specs custom results for display

        """
        Sets ITF custom results for display.
        """
        ITFQuarterSpecPath = ("Analysis", "Custom", "ITF Spec @ Quarter OLF")
        ITFHalfSpecPath = ("Analysis", "Custom", "ITF Spec @ Half OLF")
        SFSpecPath = ("Analysis", "Custom", "SF Spec @ 0.7 ITF")

        mx.set_number(ITFQuarterSpecPath, tolerance_config.get('Horiz_LowSF')[0])
        mx.set_number(ITFHalfSpecPath, tolerance_config.get('Horiz_HighSF')[0])
        mx.set_number(SFSpecPath, tolerance_config.get('Horiz_ITF')[0])

        # Perform surface processing
        perform_surface_processing()

        # Perform final analysis and display the results
        mx.analyze()
        ui.get_tab("Measurement").get_group("Acceptance Test").get_container("ITF Test").show()

        path = ("System", "Tolerance Status")
        result = mx.get_attribute_string(path)
        if result == 'Pass':
            # this is good 
            pass
        else:
            # not good we want to say it failed
            ui.show_dialog('TEST DID NOT PASS, RETAKE DATA', ui.DialogMode.error_ok)
            return

        # clean-up mask file
        os.remove(mask_file_path)

        # saving data automatically use to be manual
            # only saves 2 of the 3 things we want but not sure how to do the save reports part in the script
        ui.print(ui.PrintMode.Workspace, fr'\\C\\{SN}\\Manufacturing ATP\\ITF\\{SN}_{SN[-7]}inch_{zooms[zoom-1]}_ITF.pdf')
        mx.save_data(fr'\\C\\{SN}\\Manufacturing ATP\\ITF\\{SN}_{SN[-7]}inch_{zooms[zoom-1]}_ITF.pdf')

if __name__ == "__main__":
    main()