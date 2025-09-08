# -*- coding: utf-8 -*-
"""
Created on Tue Apr  2 14:26:45 2024


# # # # # # Public version for SeaBASS submission. File paths may not cooperate # # # # #

This is a script to replace the rho calculation excel sheet provided by Sunstone with the PSICAM
This script should open two csv files, the processes nigrosine readings from the PSICAM (after the psicam_extract_caldata_vFWM.py) and
the interpolated and converted-to-absorption readings from the LWCC.
It will also have two vectors of pure water readings and temperature corrections for such.
It will have to read in or be provided temperature for both.
Once we have those we will get averages of the PSICAM and LWCC readings, take into account the pure water and temperature, do some other calculations, and give us our Rho values across the spectrum.
From there, we want to move the old Rho file into an archive folder, and replace it with this new version in it's place to be read by the PSICAM GUI.

This sheet is inherently cumbersome as I am just adapting the excel calculations step-by-step into python. There will certainly be better ways of doing it, but this is where we are starting.

In the calculation sheet, it was basing it's calculations on the first transmittance reading, rather than the average of all 8. I belive this was an error, and it lead to the results of this script not agreeing. I changed it in the calculation sheet, and they now agree.

PsA and PsB are derrived from the same equation. PsA is the probability of a photon doing something in our sample for absorptions as observed in the LWCC.
PsB is the same probability but in pure water (an idealised situation). The relationship between these two probabilities is then compared to our observed transmittances in the PSICAM. In these equations (all the EXP functions) are the decay of light in water. The result is the reflectivity of the wall of the chamber.

Some things to watch for: Nameing! We can call the PSICAM readings transmittance, and the LWCC absorption.
THERE IS NO ABSORBANCE or ABS. This we will call optical_density or OD.
pure water values and temperature corrections are currently provided in the blank rho calc excel, but do not match pure water values from the IOCCG. Gotta figure that out.
Since the PSICAM operates on the Linux laptop, it may be hard to flawlessly plunk our new file in it's directories. Something to keep in mind.

We need to modify the two calculation scripts to output into consistant folders and with consistant names. Probably each gets a folder in the mitchell/projects/PSICAM directory, and the naming should be date based.
These intermediate files should be archived in place as we never really need them after the rho file is made.

TODO find the error in the rho calculation
TODO ensure
@author: fmiller
"""

#%%First load in packages
import pandas as pd
import numpy as np
from datetime import date
import os
import easygui
import matplotlib.pyplot as plt
from scipy.stats import median_abs_deviation

#Set your directory to the git repo
repo_dir = 'your/directory/'
os.chdir(repo_dir)
from read_LWCC import read_LWCC
from read_PSICAM import read_PSICAM
import psicam_extract_caldata_vFWM as caldata
import psicam_consolidate_raw_function_vFWM as consolidate

#%% Consolidate data raw to loa

l0a_file = consolidate.process_raw_file()

#%% Run the psicam_extract_caldata_vFWM.py script to conver the L0A file into transmittances. It will ask for a .l0A file, and for a location to spit out the new .csv cal file.
GUI = ()
ans, base, data = caldata.Run().run(GUI, filelist = l0a_file)

#%% Pull the transmittance data from the new object created, get the average for PSICAM transmittances

PSICAM_data = pd.DataFrame() #Create blank dataframe
for i in range(len(data)): #loop over the transmittance data object and append each row. First row is wavelengths.
    PSICAM_data[i] = data[i][4]
    
PSICAM_data['ave'] = PSICAM_data.iloc[:, 1:].mean(axis=1)

#%%Then load in your two data files

#LWCC_data = pd.read_excel('Z:/projects/pic-siop/PSICAM/LWCC/interpolated_nigrosine_absorption.xlsx')

#Load in the LWCC nigrosine file. The first result has the means in it.
LWCC_file = easygui.fileopenbox(title = "LWCC nigrosine file", msg = "LWCC nigrosine file",  filetypes = ["*.xlsx"])
LWCC_data, LWCC_long = read_LWCC(LWCC_file) 

LWCC_data = LWCC_data[LWCC_data['sample'] == "nigrosine"] #If there are extra samples in the LWCC dataframe

#Because the PSICAM is read from the intermediate .csv that is produced ve the extract_cal_and not the final output, we have to handle it differently from the read_PSICAM() function.
#PSICAM_file = easygui.fileopenbox(title = "PSICAM nigrosine cal file", msg = "PSICAM nigrosine cal file", default = "Z:\\projects\\", filetypes = ["*.csv"])
#PSICAM_file = "Z:\\projects\\CHALKY\\data\\PSICAM\\Nigrosine Files\\Nigrosine Files18_june_nigrosine_psicam_cal.csv"
#PSICAM_data = pd.read_csv(PSICAM_file, sep = " ", skiprows = 10, header = None)

#PSICAM_data['ave'] = PSICAM_data.iloc[:, 1:].mean(axis=1)

#PSICAM_data, PSICAM_long = read_PSICAM("Z:\projects\pic-siop\PSICAM\data_file26_mar_nigrosine_psicam_cal.csv")

#Get averages of how ever many readings you have in each. Get them both into 2nm bins from 360 to 750.

#%% #Load in the Sunstone values
abs_temp_sal_coefs = pd.read_csv(os.path.join(repo_dir, "pure_water_corrections_2025.dat"),
                      sep = "\s+", #This nifty line allows for one or more spaces!
                      comment = '%',
                      header = None)

abs_temp_sal_coefs.columns = ["wavelength", "pure_water", "temp_coef", "sal_coef"]

mask = (abs_temp_sal_coefs['wavelength'] >= 350) & (abs_temp_sal_coefs['wavelength'] <= 750)

coefs = abs_temp_sal_coefs.loc[mask]

#%%Make a dataframe of pure water and temperature corrections as from the Rho calc excel sheet
#wavelengths = np.arange(350, 752, 2) #Vector of 2nm bins from 360 to 750.
wavelengths = coefs['wavelength']
pure_water_abs = coefs['pure_water']
#pure_water_abs = (0.0141,0.0141,0.014,0.014,0.014,0.0138,0.0135,0.0136,0.0127,0.0121,0.0115,0.0107,0.0103,0.0098,0.0091,0.0085,0.0083,0.0078,0.0072,0.0072,0.0069,0.0064,0.0062,0.006,0.0055,0.0052,0.005,0.0048,0.0048,0.0047,0.0047,0.005,0.005,0.0051,0.0053,0.0054,0.0055,0.0058,0.006,0.0061,0.0064,0.0068,0.0073,0.0077,0.0083,0.0088,0.0092,0.0095,0.0097,0.0099,0.01,0.01,0.0103,0.0105,0.0107,0.011,0.0115,0.0117,0.012,0.0124,0.0129,0.013,0.0134,0.0138,0.0144,0.015,0.016,0.0172,0.0185,0.0199,0.0215,0.0233,0.0253,0.0277,0.0306,0.0338,0.0368,0.0393,0.0411,0.0422,0.0427,0.043487,0.044012,0.044564,0.045212,0.04598,0.046833,0.047751,0.048722,0.049757,0.050926,0.052306,0.053956,0.055877,0.057978,0.063396,0.065123,0.066944,0.068367,0.069482,0.070889,0.072439,0.074122,0.076024,0.078248,0.080932,0.08401,0.087731,0.092464,0.098098,0.104822,0.112603,0.121773,0.132152,0.143746,0.156772,0.171073,0.186467,0.203807,0.222589,0.240174,0.25608,0.269053,0.278788,0.284944,0.288658,0.291545,0.294308,0.297954,0.301514,0.304238,0.307158,0.310865,0.314669,0.318229,0.321827,0.325029,0.327479,0.329918,0.333217,0.337317,0.342168,0.347857,0.35351,0.359963,0.36919,0.379915,0.390865,0.401714,0.412755,0.4223,0.429937,0.435643,0.440949,0.446417,0.451204,0.455187,0.454344,0.459861,0.466261,0.473867,0.483094,0.493533,0.504897,0.518244,0.534077,0.55238,0.573117,0.596215,0.621712,0.650206,0.6826,0.719458,0.76103,0.808214,0.858036,0.919363,0.98798,1.063659,1.142947,1.238306,1.337281,1.450971,1.576709,1.709636,1.863618,2.029682,2.197331,2.339785,2.445842,2.529242,2.595717,2.640829,2.67913,2.708888,2.721572) #absorption of pure water, theoretical?
per_degree_correction = coefs['temp_coef']
#per_degree_correction = (0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00003,0.00004,0.00005,0.00006,0.00007,0.000075,0.000078,0.000081,0.000077,0.000077,0.000079,0.00008,0.000079,0.000081,0.000078,0.00008,0.000078,0.000076,0.000071,0.000067,0.000062,0.00006,0.000057,0.00006,0.000059,0.000056,0.000055,0.000056,0.000058,0.000054,0.000051,0.000052,0.000053,0.000055,0.000057,0.000061,0.000067,0.00007,0.000076,0.000084,0.000094,0.000106,0.000125,0.000142,0.000157,0.000167,0.000169,0.000168,0.000163,0.000151,0.000135,0.000122,0.000113,0.000101,0.000089,0.00008,0.000072,0.000062,0.000058,0.000053,0.000049,0.000044,0.000047,0.000044,0.000042,0.000039,0.000031,0.000024,0.000014,0.000004,-0.0000022,-0.0000077,-0.0000088,-0.0000077,-0.0000033,0.000006,0.000024,0.000045,0.000073,0.000107,0.000153,0.000205,0.000267,0.000329,0.000398,0.000484,0.000597,0.000718,0.000845,0.000961,0.00104,0.001057,0.001025,0.000963,0.00088,0.000781,0.000696,0.000609,0.000512,0.000417,0.00034,0.00026,0.000186,0.000121,0.000047,-0.0000277,-0.00009,-0.00015,-0.0001999,-0.00023,-0.0002488,-0.0002766,-0.0002944,-0.0002822,-0.0002599,-0.0002111,-0.00015,-0.0000955,-0.0000433,-0.0000144,-0.0000144,-0.0000233,-0.0000655,-0.0001255,-0.0001811,-0.0002233,-0.0002599,-0.0003144,-0.0003655,-0.0004033,-0.0004244,-0.0004477,-0.0004544,-0.0004522,-0.00044,-0.0004066,-0.00036,-0.0002988,-0.00021,-0.0000933,0.000061,0.000259,0.000514,0.000846,0.001243,0.001723,0.002265,0.002885,0.003564,0.004305,0.005103,0.005963,0.0065,0.0074,0.0086,0.0102,0.0121,0.014,0.0151,0.0156,0.0154,0.0149,0.014,0.0131) #Per degree correction for difference between pure water and your nigrosine temperature

#We may need to clip these to the lengths of our PSICAM and LWCC readings....
#Pad any short vectors with NaNs. Why are the PSICAM readings stopping at 730??
LWCC_data = LWCC_data[LWCC_data['wavelength'].isin(wavelengths)] #This clips the LWCC data to match the wavelngths vector, and matches the wavelengths as well!
#LWCC_data = LWCC_data.reindex(range(len(wavelengths)))
PSICAM_data = PSICAM_data.reindex(range(len(wavelengths))) #This pretty much just pads the PSICAM with NANs to match the length of wavelength vector.
#%%Temperature of nigrosine in the PSICAM. Pulled from one of the reads in the .l0a file.
#This should accomodate the double headers that show up sometimes.

# Function to check if a value is numeric
def is_numeric(value):
    try:
        float(value)  # Try converting to a number
        return True
    except ValueError:
        return False

# Choose the correct value
nigrosine_temp = data[1][3] if is_numeric(data[1][3]) else data[2][3]
#nigrosine_temp = data[1][3]

#%%Pure water correction, which is per degree of temperature difference between pure water reference (generally 20C) and whatever temperature you measured the nigrosine at.
#format is: LWCC average + pure water absorption - (20 - your nigrosine temp) * temp correction
pure_water_abs = np.array(pure_water_abs).reshape(-1)  # Reshape to a 1-dimensional array
per_degree_correction = np.array(per_degree_correction).reshape(-1)
LWCC_temp_corrected = LWCC_data['absorption_mean'] + pure_water_abs - (20 - nigrosine_temp) * per_degree_correction

temp_corrected_abs_pure_water = pure_water_abs - (20 - nigrosine_temp) * per_degree_correction

#Works! That is, matches the calculation excel!

#%%TAB has already been calculated by the psicam_extract_caldata_vFWM.py, so it's just the average of the PSICAM transmittances.
TAB = PSICAM_data['ave'].to_numpy() #The vector of average PSICAM transmittances

#%%Next up is Ps(aA,r), which we will call PsA whatever that is. It takes in the temperature corrected LWCC absorptions and the radius of the chamber, which is 0.045 meters.
#=(1/(2*H5^2*$C$1^2))*(1-EXP(-2*H5*$C$1)*(2*H5*$C$1+1))
#=(1/(2*temp corrected LWCC^2*radius^2))*(1-EXP(-2*temp corrected LWCC*radius)*(2*temp corrected LWCC*radius))
radius_chamber = 0.045
PsA = (1 / ((2 * LWCC_temp_corrected**2) * (radius_chamber**2)) * (1 - np.exp(-2 * LWCC_temp_corrected * radius_chamber) * ((2 * LWCC_temp_corrected * radius_chamber) + 1))).to_numpy()

#Fixed it! Very particular (), expecially with the np.exp() and with the +1 at the end. Careful!
#%%Next is Ps(aB,r) which we will call PsB, whatever THAT is. It takes in the temperature correction factor for pure water per degree, and the radius of the chamber which is 0.045 meters
 #=(1/(2*E5^2*$C$1^2))*(1-EXP(-2*E5*$C$1)*(2*E5*$C$1+1))
#=(1/(2*temp correction^2*radius^2))*(1-EXP(-2*temp correction*radius)*(2*temp correction*radius+1))
PsB = (1 / ((2 * (temp_corrected_abs_pure_water**2)) * (radius_chamber**2))) * (1 - np.exp(-2 * temp_corrected_abs_pure_water * radius_chamber) * ((2 * temp_corrected_abs_pure_water * radius_chamber) + 1))

#Does Match!
#%% Lastly is the rho calc. It takes in TAB, which is just the average of transmittances of the PSICAM, the temperature corrected LWCC absorptions, the temperature correction factor per degree, both PsA and PsB, and the radius of the diffuser, which is 0.04.
#=   (I5*EXP(-E5*$C$2)*K5-EXP(-H5*$C$2)*J5)
#/
#((I5*EXP(-E5*$C$2)*J5*K5)-(EXP(-H5*$C$2)*J5*K5))
#=(TAB*EXP(-temp_corrected_abs_pure_water*radius of diffuser)*PsB-EXP(-temp corrected LWCC*radius of diffuser)*PsA)/((TAB*EXP(-temp_corrected_abs_pure_water*radius of diffuser)*PsA*PsB)-(EXP(-temp corrected LWCC*radius of diffuser)*PsA*PsB))
radius_diffuser = 0.04

def calculate_rho(I5, E5, C2, K5, H5, J5):
    numerator = ((I5 * np.exp(-E5 * C2) * K5) - np.exp(-H5 * C2) * J5)
    denominator = ((I5 * np.exp(-E5 * C2) * J5 * K5) - np.exp(-H5 * C2) * J5 * K5)
    result = numerator / denominator
    return result

calculate_rho(I5 = TAB, E5 = temp_corrected_abs_pure_water, C2 = radius_diffuser, K5 = PsB, H5 = LWCC_temp_corrected, J5 = PsA)
#This function works if you want to use it.

rho = (TAB * np.exp(-temp_corrected_abs_pure_water * radius_diffuser) * PsB - np.exp(-LWCC_temp_corrected * radius_diffuser) * PsA) / ((TAB * np.exp(-temp_corrected_abs_pure_water * radius_diffuser) * PsA * PsB) - (np.exp(-LWCC_temp_corrected * radius_diffuser) * PsA * PsB))

#This yields the same as the function above, you get to choose what you use.
#Matches the excel now that the transmittance is being read as the average.

#%% Format the rho values with wavelengths
rho = rho.reset_index(drop = True)
rho_export = pd.DataFrame({'wavelength': wavelengths, 'rho': rho}).dropna().reset_index(drop=True)

#%% Load in running average and plot it out compared to the rho you just calculated
%matplotlib inline
all_good_rhos = pd.read_csv(os.path.join(repo_dir, "good_rhos.csv"))

rolling_average = pd.DataFrame({'wavelength' : all_good_rhos['wavelength'], 
                                'rolling_average' : all_good_rhos.iloc[:, 1:].mean(axis = 1)})

#%% Calc MAD median absolute difference between the rolling average and the new rhos

#mad = (rho_export['rho'] - rolling_average).abs().median()
#print("Your MAD is:", mad)

#mad2 = median_abs_deviation(rho_export['rho'], rolling_average)
#mad2
#%% Plot the two and compare
plt.plot(rolling_average['wavelength'], rolling_average['rolling_average'], label = "Rolling Average")
plt.plot(rho_export['wavelength'], rho_export['rho'], label = "New rho")
plt.legend(loc='lower left')
plt.title("New vs. running average")
plt.show()
#%% Plot some stats for your edification
%matplotlib inline
#Some 550nm over time
nm550 = all_good_rhos[all_good_rhos['wavelength'] == 550].T.reset_index()
plt.plot(nm550.iloc[1:, 0], nm550.iloc[1:, 1])
plt.axhline(y=float(rho_export[rho_export['wavelength'] == 550].rho), color = "red", label = "Rho you just calculated")
plt.legend(loc="right")
plt.title("550nm over time in the rolling average rho")
plt.show()

#%% Plot out all rho's in the average and see how the new one compares
%matplotlib inline
plt.plot(all_good_rhos['wavelength'], all_good_rhos.iloc[:, 1:], label = "Old Rhos")
plt.plot(rho_export['wavelength'], rho_export['rho'], label = "New rho")
plt.legend(loc='lower left')
plt.title("New vs. old rhos")
plt.show()

#%% prompt for input, branching paths for good or bad value
from datetime import date
date = os.path.basename(l0a_file)[0:6]



#Ask for a yes or no response to the fit. Strip() removes any spaces that might get in there.
response = input("Is it good? y/n: ").strip()

if response == "y":
    #Output is always the same
    output_directory = repo_dir
    
    #all_good_rhos[f"{date}"] = rho_export['rho'] #Add new rho to good rho dataframe
    #all_good_rhos.to_csv("Z:\\instruments-software-protocols\\PSICAM\\rho_file_archive\\good_rhos.csv", index = False) #Export it! Overwrites the csv, so be careful!

    #Get the mean of the two. Should we do this a different way?
    new_rolling = rho_export.copy()  # Ensure we're not modifying the original
#    new_rolling['rho'] = (rolling_average.set_index('wavelength')['rolling_average'] + rho_export.set_index('wavelength')['rho']) / 2
 #   new_rolling.reset_index(inplace=True, drop=True)  # Restore 'wavelength' as a column if needed
    
    #Trying a different method
    rolling_average['wavelength'] = rolling_average['wavelength'].astype(float)
    rho_export['wavelength'] = rho_export['wavelength'].astype(float)

    merged = pd.merge(rolling_average, rho_export, on='wavelength', how='inner')
    new_rolling['rho'] = (merged['rolling_average'] + merged['rho']) / 2

    
    #Smash the directory and the date together and a .dat suffix
    filepath = os.path.join(output_directory, f"rolling_rho_{date}.dat")

    #Export as tab deliminted, no headers or index.
    new_rolling.to_csv(filepath, sep='\t', header=False, index=False)
    
    print("Good fit! New rho added to rolling archive and to output directory!")
    
else: #If it's not a good match ...
    print("Bad fit, not added to rolling average")


#%% Archive new rho file, whether it's good or bad!
from datetime import date
date = date = os.path.basename(l0a_file)[0:6]

#Also write out the rho file for archival purposes
#Smash the directory and the date together and a .dat suffix
filepath = os.path.join(repo_dir, f"rho_{date}.dat")

#Export as tab deliminted, no headers or index.
rho_export.to_csv(filepath, sep='\t', header=False, index=False)





