# gnats\_psicam\_seabass\_public

Public repo for PSICAM processing code for the GNATS experiment for PVST and SeaBASS



File descriptions:

 	example\_rho\_aug\_2025.dat - Example rho file from August 2025

 	pure\_water\_corrections\_2025.dat - Pure Water corrections used in calculating absorption. Compiled by Sunstone Scientific, derived from . Also contains temperature and salinity corrections experimentally determined by the Marine Optics Lab at Bigelow in February 2025.

 	psicam\_fw102c\_avantes\_2207581U1\_2025\_corrections.ini - Initialization file used in calculating Rho and Absorption. Sets wavelength bins, links pure water values, salinity \& temperature corrections.

&nbsp;	12\_aug\_nigrosine\_lwcc.xlsx - Example Liquid Waveguide Capillary Cell nigrosine reading file, used for calculating rho

&nbsp;	13-Aug-Nigrosine\_psicam.raw - Example PSICAM nigrosine file. Used for calculating rho.

&nbsp;	good\_rhos.csv - Running log of good rho values calculated each day of measurements. Used to create a running average if desired.

&nbsp;	g250424\_G9\_psicam.raw - example PSICAM raw file from GNATS cruise g250424

&nbsp;	







Script Descriptions:

&nbsp;	glance\_PSICAM.py - A quick function to look at any PSICAM file (.RAW, .L0A, or .ABS) to look for any oddities in the individual reads.

&nbsp;	read\_LWCC.py - A function to open Liquid Waveguide Capillary Cell files from an Avantes Spectrometer. Needed for RHo calculation.

&nbsp;	rho\_calculation.py - Function to calculate the reflectivity of the interior of the PSICAM sphere. Adapted by Farley Miller from Sunstone Scientific.

&nbsp;	psicam\_calculate\_abs\_vFWM.py - Function to calculate absorption of a sample.  Adapted by Farley Miller from Sunstone Scientific.

&nbsp;	psicam\_extract\_caldata\_vFWM.py - Function called by other scripts. Adapted by Farley Miller from Sunstone Scientific.

&nbsp;	read\_PSICAM.py - Function called by other scripts. Written by Farley Miller.













# PSICAM Calibration (rho file creation)

Calibrating the PSICAM requires frequent measurment of the dye nigrosine near-simultainiously in the PSICAM and LWCC to create a rho file of reflectances per wavelengths.
This is now done in a single step via **rho\_calculation.py**. This script will ask for a LWCC .xlsx file, then a PSICAM .raw file, each of nigrosine. This then calls the script **psicam\_consolidate\_raw\_function.py** which converts the .raw to a .l0a. Then it calls the script **psicam\_extract\_caldata\_vFWM.py** which converts this .l0a into transminttance readings. Then, following the excel calulation script provided by Sunstone. This script will plot out the rho you just calculated against the current rolling average rho and ask if it's a good fit. If you say yes, it will add this rho to the rolling average, create a new rolling average in the PSICAM instrument folder: **"Z:\\instruments-software-protocols\\PSICAM\\rho\_file\_archive"** . If you select 'no' it will not do that. Either way, it will create a single rho file in the rho\_archive folder.
The script **psicam\_extract\_caldata\_vFWM.py** is to be used to extract Nigrosine calibration data from .l0a files form the PSICAM. This function is supposed to be part of the PSICAM GUI, but is not. This script was not functioning as delivered, but has been edited to work now. Use in conjuncture with LWCC Nigrosine Interpolation.py to extract nigrosine readings from both the LWCC and PSICAM, to calculate a new set of Rho values. The date handling and naming for rhos is a little clunky, as it just takes the first few characters from the .raw file name which SHOULD be something like 14\_nov or whatever.

# PSICAM data processing

The data processing steps for .raw to .abs files can be done in the PSICAM gui, or can be run via **psicam\_calculate\_abs\_vFWM\_pic-siop.py**. This script asks for a .raw file, and a rho, and converts the raw to an .abs file in the same directory. It will also create a .l0a file in the same directory for record keeping. You can use either the rolling rho for that day, or any rho you want.

# read\_PSICAM() and read\_LWCC()

read\_LWCC.py and read\_PSICAM.py are python functions that read LWCC .xlsx and PSICAM .abs files respectivly. They SHOULD format the data in two differnt long formats: The first output, LWCC/PSICAM\_med is a dataframe of medians and standard deviations combining all replicates (three each for the PSICAM usually, and as many as you want for the LWCC). The second output,  LWCC/PSICAM\_long is all the readings for all the replicates in very long format. This second format works well with the seaborn relplot funcitons, and can be filtered for other uses. The LWCC/PSICAM\_med dataframe is just an aggregate() of this long version.

These functions are kept generic, and just pass along whatever sample and file name they are given. Other, project specfic, functions extract metadata from sample names (see pic-siop and CHALKY scripts for examples of these).

## read\_LWCC

read\_LWCC looks for sample names in the 6th row. Not ideal, but here we are. It also corrects for salinity interference. It takes an argument, salinity, default = 0. The default is 0 because we mostly use the LWCC to read nigrosine for the PSICAM calibrations.



