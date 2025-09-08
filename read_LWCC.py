# -*- coding: utf-8 -*-
"""
Created on Mon Mar  4 14:40:04 2024

This script reads in a LWCC excel file and spits out two long-format dataframes as results: The first is the averages and stdev for all replicates based  on sample names. The second is all the data (all samples and all replicates) in very long format.
Seaborn likes the very long format to do it's own means and stdev, but maybe the other format is helpful too.
Most of the metadata has been preserved, but if you want to add other stuff you can, it should just get passed along...



#TODO Is it correct to change the 5's (which I think are saturated or erroneous readings) into NaNs?
#TODO Make a temperature correction section! You need a vector of correction facters per degree at wavelengths, then multiply by the difference in degrees between sample and reference. Usually this will be zero because your samples are at room temerature, but it may be different at times!

@author: fmiller
"""


#To use this is another script, write:
    # import read_LWCC as read_LWCC
import pandas as pd
import numpy as np
import os
#Set your directory to the git repo
repo_dir = 'your/directory/'
os.chdir(repo_dir)

def read_LWCC(file, skiprows = 5, sheet_name = 0, salinity = 0):
    #Load Data
    #df = pd.read_excel(file)
    df = pd.read_excel(file, skiprows = skiprows, sheet_name = sheet_name) 
    
    #Replace any 5's with NAs. I THINK the 5s are in error. Maybe look closer at this.
    df.replace(5, np.nan, inplace = True)
    
    
    #Extract the 6th row as column names. This is where you will get errors with the sample names if they were in another row!
    #column_names = df.columns.tolist()
    
    #Pull out wavelengths, make a mask of TRUE/FALSE for values
    #PSICAM is from 360 to 750, but the LWCC reads a ton of shorter and longer wavelengths if you want.
   # wavelengths = df.iloc[5:, 0] #Pulls out the wl's, fromt he first column
    #mask = (wavelengths >= 300) & (wavelengths <= 750)
    mask = (df['Wavelength [nm]'] >= 300) & (df['Wavelength [nm]'] <= 750)
    
    #You gotta change this indexing value to fit your rows of text!!
    df = df.iloc[5:, :] #Apply the mask to the df, cutting out the first rows of text
    filtered_df = df.loc[mask]
    
    #Convert absorbance columns to numeric
    absorbance_cols = filtered_df.columns[1:]
    filtered_df[absorbance_cols] = filtered_df[absorbance_cols].apply(pd.to_numeric, errors='coerce')
    
    #Create a matrix of 0's in the same shape as our abs. Also create 2nm bins of the wavelengths.
    #PSICAM is from 360 to 750, but the LWCC reads a ton of shorter and longer wavelengths if you want.
    interpolated_wavelengths = np.arange(300, 752, 2)  #Create array for 2nm bins. End number is EXCLUSIVE.
  #  interpolated_absorbances = np.zeros((len(interpolated_wavelengths), filtered_df.shape[1]-1))
    
    
    #Interpolate the absorbances across 2nm bins. I'm not super sure how this works...
 #   for i in range(1, filtered_df.shape[1]):
 #       interpolated_absorbances[:, i-1] = np.interp(interpolated_wavelengths, filtered_df.iloc[:, 0], filtered_df.iloc[:, i])
    
    #Create a new DataFrame with interpolated values
 #   interpolated_df = pd.DataFrame(interpolated_absorbances, columns = column_names[1:])
 #   interpolated_df.insert(0, 'wavelength', interpolated_wavelengths)
    
    #Create a new columns of absorpTION, for easier comparison to PSICAM data
 #   absorption_df = interpolated_df.copy()  #Create a copy of the original DataFrame
 #   absorption_df.iloc[:, 1:] = interpolated_df.iloc[:, 1:] * 2.3026
    
    #try to pivot it longer to be easier to work with
  #  absorption_long = pd.melt(absorption_df, id_vars = ['wavelength'], var_name = 'sample', value_name = 'absorption')
    
    #Also transform the OD to long format
 #   OD_long = pd.melt(interpolated_df, id_vars = ['wavelength'], var_name = 'sample', value_name = 'optical_density')
    
    #Merge them both together because you might want both!
 #   merged_df = pd.concat([absorption_long, OD_long['optical_density']], axis=1)
  #  result_df = merged_df.groupby(['sample', 'wavelength']).agg(absorption_mean = ('absorption', np.mean), absorption_sd = ('absorption', np.std)).reset_index()
    
    #Make the wavelengths numeric
  #  result_df['wavelength'] = pd.to_numeric(result_df['wavelength'])
    
    #Make an instrument column that tells you where it came from
  #  result_df['instrument'] = "LWCC"
 #   merged_df['instrument'] = "LWCC"
    
    
## Deal with salnity corrections
#Load in the sal coeffecients:
    sal_coeff = pd.read_csv(os.path.join(repo_dir, "LWCC_sal_coeffecients.csv"), header = None)
    sal_corr = sal_coeff.iloc[:, 1] * salinity #This will be all zeros for salinity = 0. Good!
    
    sal_corr_df = pd.DataFrame({'wavelength': interpolated_wavelengths, 'sal_corr': sal_corr})


    # # # Works great, now we test Cath's binning method # # # #
    
    
    wl_binEdges = np.concatenate((interpolated_wavelengths - 1, [751]))
    
 #   Now we can group our filtered_df based on these wavelength bins, and take the mean of each bin. To do this, we need to first use pd.cut to determine the correct bin for every row
    
    wlbin = pd.cut(filtered_df.iloc[:,0],wl_binEdges)
    
  #  Now we add this to our filtered_df
    
    filtered_df.insert(1, 'wlbin', wlbin)
    
   # And do the groupby and mean operations
    
    OD_df_cm = filtered_df.groupby('wlbin').mean()
    
  #  Add the wavelength bin centers back into the dataframe
    
    OD_df_cm.insert(0,'wavelength',interpolated_wavelengths)
    
 #   And remove the bin edges column. To do this, we have to first reset the index, because the bin edges column is actually set as the index. This then turns it into a regular column, which we can drop.
    
    OD_df_cm.reset_index(inplace=True)
    
    OD_df_cm.drop(columns='wlbin',inplace=True)
    
  #  Let's change this to long format
    
   # OD_df_cm.set_axis(column_names, axis = 1, inplace = True)
    
   # OD_df_cm.rename(columns = {'Wavelength [nm]' : 'wavelength'}, inplace=True) 
   #FM I cut this out because the column names were already correct, but we just had to drop the 'wavelength [nm]' column.
    OD_df_cm.drop(columns=['Wavelength [nm]'], inplace=True)
    
    
    #Melt and cast into long format
    OD_long_cm = pd.melt(OD_df_cm, id_vars = ['wavelength'], 
                      var_name = 'sample', value_name = 'optical_density')
    
  #  And finally, let's convert to absorption values
    OD_long_cm['raw_abs'] = OD_long_cm['optical_density'] * np.log(10)
    OD_long_cm = OD_long_cm.merge(sal_corr_df, on = 'wavelength')
    OD_long_cm['absorption'] = OD_long_cm['raw_abs'] - OD_long_cm['sal_corr']
    
    
    
    #Back to cath's method
   # a_values = OD_long_cm['optical_density'] * np.log(10)
    
        
    
    #just copy it to a new name
    merged_df_cm = OD_long_cm.copy()
    
    #Add in the absorption values you created.
   # merged_df_cm.insert(3,'absorption',a_values)
    
    #Create a 'read' column that numbers (starting with 1!) each replicate for each sample name
   # merged_df_cm['read'] = merged_df_cm['sample'].str.extract(r'(\d+)').fillna(0).astype(int) + 1
    #Remove the numbers after the sample names.
    merged_df_cm['sample'] = merged_df_cm['sample'].str.split('.').str[0]
     
    #Trying another approach to the read column
    merged_df_cm = merged_df_cm.sort_values(by=["sample", "wavelength"])

# Create the 'read' column by grouping by sample and counting the replicates
    merged_df_cm['read'] = merged_df_cm.groupby(['sample', 'wavelength']).cumcount() + 1

 
    
    #Create a new dataframe that has the OD and absorption means and SDs for each wavelength for each sample. That is to say, average all replicate observations together.
    mean_df = merged_df_cm.groupby(['sample', 'wavelength']).agg(absorption_mean = ('absorption', np.mean), absorption_sd = ('absorption', np.std), OD_mean = ('optical_density', np.mean), OD_sd = ('optical_density', np.std)).reset_index()
    
   # Make an instrument column that tells you where it came from
    mean_df['instrument'] = "LWCC"
    merged_df_cm['instrument'] = "LWCC"
    
    #Make a file name column to tell you which file it came from
    mean_df['file'] = os.path.basename(file)
    merged_df_cm['file'] = os.path.basename(file)
    
    print("# # # # # # If your sample names are not working, open the LWCC excel and put the sample names in the 6th row! # # # # # # ")
    
    return mean_df, merged_df_cm
    #Wite it out to a csv!
    #interpolated_df.to_excel('Z:/projects/pic-siop/PSICAM/LWCC/interpolated_FSW_tea_data.xlsx', index=False)
    #absorption_df.to_excel('Z:/projects/pic-siop/PSICAM/LWCC/interpolated_nigrosine_absorption.xlsx', index=False)