# -*- coding: utf-8 -*-
"""
Created on Friday 4 April 2025

This is a truncated version of read_PSICAM that will read any level of PSICAM file (raw, l0a, abs) and plot it out by individual read and by median of samples (by sample name)

It should be able to handle any typos in sample names (that can be plotting by read number) and not care about mis-clicks.
    In fact, can it tell you if the file is in the order expected? That is, did you miss a reference reading, or have 4 reads of something? Maybe print out the SampleNR name or each read number name and the user can check....

"""
import pandas as pd
import re
import os
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt



def glance_PSICAM(file):
    
    filetype = os.path.splitext(file)[1]
    
    if filetype == '.raw':
        skiprows = 4
        
    if filetype == '.l0a':
        skiprows = 6
        
    if filetype == '.abs':
        skiprows = 4
   #Read in just the 5th line for column names
    colnames = pd.read_csv(file, skiprows = skiprows, nrows = 0, sep = ' ').columns.tolist()
    
    if filetype == '.raw':
           headers = ['sample','sampleNr','Temp','Sal']
           colnames[1:1] = headers
           
    if filetype == '.l0a':
           headers = ['date/time','sample','sampleNr','Temp','Sal', 'inttime']
           colnames[0:1] = headers
                
    
    #Read it in again skipping all the % lines.
    data = pd.read_csv(file, comment = '%', sep = ' ', header = None)
    #Reassign the colnames as the column names
    data.columns = colnames
    #Remove the leading % from the colnames.
    data.columns = data.columns.str.lstrip('%')
    
    if filetype == ".raw":
        data.drop(['descr', 'wavelengths:'], axis = 1, inplace = True)
        
    if filetype == ".l0a":
        data.drop(['inttime'], axis = 1, inplace = True)

    
    #Melt down the data into long format, keeping all the metadata
    long_df = pd.melt(data, id_vars = data.columns[0:5], var_name = "wavelength", value_name = "absorption")
    
    #Create two new columns from the samplNr column, one that is just the same name, and one that is the reading number to use for averaging later.
    
    long_df['long_name'] = long_df['sample'] + "_" + long_df['sampleNr']
        #Also removes trailer _ that was sometimes getting left in.
    long_df['sample'] = long_df['sampleNr'].apply(lambda x: re.sub(r'#\d+', '', x).rstrip('_'))
    long_df['read_num'] = long_df['sampleNr'].apply(lambda x: re.search(r'#(\d+)', x).group(1))
    
    #Convert to numeric objects where possible
    long_df['read_num'] = pd.to_numeric(long_df['read_num'], errors='coerce')
    long_df['wavelength'] = pd.to_numeric(long_df['wavelength'], errors='coerce')
    

    
    #Alternative method?
    med_df = long_df.groupby(['sample', 'wavelength']).agg(absorption_med = ('absorption', np.median), absorption_sd = ('absorption', np.std)).reset_index()#
    #Above we group the long format by sample name and wavelength to average all the reads together. Also creates the standard deviation of the med. You gotta reset the index otherwise it gets confused. This unfortunately drops all the metadata which we have to add back in, coming up next!

    #Convert wavelength to numeric    
    med_df['wavelength'] = pd.to_numeric(med_df['wavelength'], errors='coerce')


    #Get the metadata, then merge it into the med_df
    #metadata = long_df[['sample', 'wavelength', 'date/time']].drop_duplicates() #Here we drop any duplicate rows because the metadata is repeating, I guess...
    #mean_df = pd.merge(med_df, metadata, on = ['sample', 'wavelength']) #Merge 'em!

    
    #add the date/time back into the med_df
    date = str(long_df['date/time'].iloc[0])[:8]
    med_df['sample_date'] = date
    
    #Make a file name column to tell you which file it came from
    med_df['file'] = os.path.basename(file)
    long_df['file'] = os.path.basename(file)
    

    plot = sns.relplot(data = long_df,
                kind = "line",
                x = "wavelength",
                y = "absorption",
                hue = "long_name",
                ci = None)
    plt.title(os.path.basename(file))
    
    return plot





