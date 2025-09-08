# -*- coding: utf-8 -*-
"""
Created on Wed Nov 15 15:38:21 2023

@author: fmiller
#This script should open the post-processing files from the PSICAM GUI, atot and acdom .abs files

This script reads in a PSICAM excel file and spits out two long-format dataframes as results: The first is the averages and stdev for all replicates based  on sample names. The second is all the data in very long format.

It's smart enough to read files of different lengths, and with random lines interjected (such as if you change the integration time). 
It's smart enough to tell if it is a cdom or chlorophyll file and it will assign the 'reading' column accordingly


TODO Make it WAY smarter, and pull out the data automatically with correct columns etc.
TODO in this, make it ID if it's UW or CTD, and if CTD pull out niskin number...
        OR, maybe pull out niskin number either way, and the UWs get NAs?
        Actually, I think this function should stand on it's own as a general use function. Just return in 'sample' whatever was inpout in the PSICAm GUI, and let the next script pull out what's inportant at the time. OK!

"""
import pandas as pd
import re
import os
import numpy as np


def read_PSICAM(file):
 #   wavelengths = pd.read_csv(file,
 #                      sep = ' ',
 #                      skiprows = 4,
 #                      nrows = 1,
#                       header = None)
    
    
    # Read all lines from the file into an object 'lines'
 #   with open(file, 'r') as f:
#        lines = f.readlines()
    
    # Find the index of the last line starting with '%'
  #  last_index = None
  #  for i in range(len(lines) - 1, -1, -1):
 #       if lines[i].startswith('%'):
 #           last_index = i
 #           break
    
    #This pulls out the data after the last line with a %. This method may break down if the data is structured too differently in other tests.... 
  #  data = pd.read_csv(file,
   #                    sep = ' ',
   #                    skiprows = last_index + 1,
   #                    header = None)
    
   #Read in just the 5th line for column names
    colnames = pd.read_csv(file, skiprows = 4, nrows = 0, sep = ' ').columns.tolist()
    
    #Read it in again skipping all the % lines.
    data = pd.read_csv(file, comment = '%', sep = ' ', header = None)
    #Reassign the colnames as the column names
    data.columns = colnames
    #Remove the leading % from the colnames.
    data.columns = data.columns.str.lstrip('%')

    
   # data = data.rename(columns = wavelengths.loc[0, :]) #rename the columns to wavelengths and sample ID, etc.
    
    #Next we clean off the '#number' off each sample name, then get only the unique sample names.
    #samples = [re.sub(r'#\d+$', '', name) for name in data.loc[:, 'sampleNr']]
    #samples = np.unique(samples)
    
    
    #Melt down the data into long format, keeping all the metadata
    long_df = pd.melt(data, id_vars = data.columns[0:5], var_name = "wavelength", value_name = "absorption")
    
    #Create two new columns from the samplNr column, one that is just the same name, and one that is the reading number to use for averaging later.
        #Also removes trailer _ that was sometimes getting left in.
    long_df['sample'] = long_df['sampleNr'].apply(lambda x: re.sub(r'#\d+', '', x).rstrip('_'))
    long_df['read_num'] = long_df['sampleNr'].apply(lambda x: re.search(r'#(\d+)', x).group(1))
    
    #Convert to numeric objects where possible
    long_df['read_num'] = pd.to_numeric(long_df['read_num'], errors='coerce')
    long_df['wavelength'] = pd.to_numeric(long_df['wavelength'], errors='coerce')
    
    #Create another that is the station name
#    long_df['station'] = long_df['sampleNr'].apply(lambda x: re.search(r'_(UW\d+)', x).group(1) if re.search(r'_(UW\d+)', x) else None)        

    #Here we try to get either CTD info or UW info...
#    def extract_station_info(x):
#        uw_match = re.search(r'_(UW\d+)', x) #Looks for "UW"
#        ctd_match = re.search(r'(CTD\d+S)_(\d+)', x) #Looks for "CTD"
#        if uw_match:
#            return uw_match.group(1), None #Returns x from above regex, which is station name, and "None" for the niskin number
#        elif ctd_match:
#            return ctd_match.group(1), ctd_match.group(2) #returns x1 and x2 from above regex, which is the station name and the niskin number
#        return None #If no match, you get nothing!

    #Apply the function to the sampleNr column. This will fill the niskin number with none if it's an UW sample.
#    long_df[['station', 'niskin']] = long_df['sampleNr'].apply(lambda x: pd.Series(extract_station_info(x))) 
    
    #Alternative method?
    med_df = long_df.groupby(['sample', 'wavelength']).agg(absorption_med = ('absorption', np.median), absorption_sd = ('absorption', np.std)).reset_index()#
    #Above we group the long format by sample name and wavelength to average all the reads together. Also creates the standard deviation of the med. You gotta reset the index otherwise it gets confused. This unfortunately drops all the metadata which we have to add back in, coming up next!

    #Convert wavelength to numeric    
    med_df['wavelength'] = pd.to_numeric(med_df['wavelength'], errors='coerce')


    #Get the metadata, then merge it into the med_df
    #metadata = long_df[['sample', 'wavelength', 'date/time']].drop_duplicates() #Here we drop any duplicate rows because the metadata is repeating, I guess...
    #mean_df = pd.merge(med_df, metadata, on = ['sample', 'wavelength']) #Merge 'em!
    
    
    # #Make an instrument column that tells you where it came from
    med_df['instrument'] = "PSICAM"
    long_df['instrument'] = "PSICAM"
    
    #add the date/time back into the med_df
    date = str(long_df['date/time'].iloc[0])[:8]
    med_df['sample_date'] = date
    
    #Make a file name column to tell you which file it came from
    med_df['file'] = os.path.basename(file)
    long_df['file'] = os.path.basename(file)
    
    #Make a tag for atot or acdom based on the file name
    def extract_type(file_name):
        match = re.search(r'_(atot|acdom)\.abs$', file_name)
        if match:
           return match.group(1)
        else:
           return None

    #Apply the function to the 'file' column in both the med_df and long_df
    med_df['type'] = med_df['file'].apply(extract_type)
    long_df['type'] = long_df['file'].apply(extract_type)
    #Returns both the average dataframe and the long format with all reads in it.
    return med_df, long_df

    






