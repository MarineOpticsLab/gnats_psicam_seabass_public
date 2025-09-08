#!/usr/bin/env python
# -*- coding: UTF-8 -*-.

"""
THIS PROGRAM IS EXPERIMENTAL AND IS PROVIDED "AS IS" WITHOUT
REPRESENTATION OF WARRANTY OF ANY KIND, EITHER EXPRESS OR
IMPLIED. THE ENTIRE RISK AS TO THE QUALITY AND PERFORMANCE OF
THE PROGRAM IS WITH THE USER.

COPYRIGHT (C) 2011 BY HZG/KOF

extracts calibration data from PSICAM raw-data
@author: Schoenfeld, Röttgers

@change: 
-Header added to output file

Last change: 2021-01-16
Farley Miller update March 2024: This was not indexing correctly, and a couple other small issues. I resolved these in this version. Click Run All and feed it your file.
"""

import sys,  os, shutil, time
import numpy as np
from scipy.optimize import fmin
from scipy import interpolate
if sys.version_info.major==3:
    import tkinter as Tkinter
    from tkinter import ttk, filedialog,  messagebox,  simpledialog
    p2=False
elif sys.version_info.major==2:
    import Tkinter as Tkinter
    import tkFileDialog as filedialog
    import  tkMessageBox as messagebox
    import tkSimpleDialog as simpledialog
    p2=True
    
workdir=os.path.dirname(os.path.abspath(__file__))
datadir=workdir+'/data/'    


class Record():
    """dummy class for creating records
    usage: 
        name=Record()
        name.item=0
    """
    pass

class Run(object):
        
    def compute_transmittance(self, GUI, 
                    sample_spec,  mq_spec, sample_spec_fluo, mq_spec_fluo, 
                    temp_sample, salt_sample, temp_ref, date_time, sample_name):
        #self.data.append([temp_ref, temp_sample])
        
        _transm=sample_spec/mq_spec 
        self.data.append([date_time, sample_name, temp_ref, temp_sample, _transm])  
        return _transm
        
    def np_array(self, ar):
        return np.array(ar.split('[ms]=')[1].split()[1:], dtype=float)
        
    def output(self,fpw):
        fpw.write('%s'%'%Transmittance data of calibration measurements for calculation of PSICAMs wall reflectivity! \n')
        fpw.write('%s'%'%first column: wavelength in nm, column 2 to end: transmittances (0-1) \n')
        if len(self.data)<2:
            print('NO calibration data in data file!')
            ans=2
            return ans
        for i in range(len(self.data)):
            #print(i, self.data[i][3])
            fpw.write('%s '%self.data[i][0])
        fpw.write('\n')
        for i in range(len(self.data)):
            fpw.write('%s '%self.data[i][1])
        fpw.write('\n')
        for i in range(len(self.data)):
            fpw.write('%s '%self.data[i][2])
        fpw.write('\n')
        for i in range(len(self.data)):
            fpw.write('%s '%self.data[i][3])
        fpw.write('\n')
        
        for i in range(len(self.data[0][4])):
            for j in range(len(self.data)):
                fpw.write('%s '%self.data[j][4][i])
            fpw.write('\n')
        ans=1
        return ans

        #for sp in spec:
         #   fpw.write(' %.5f'%sp)
        #fpw.write('\n')
    ############################################################################################################
    
    def run(self, GUI, filelist=()):
        ans=0
        self.data=[]
        #self.data=np.array(data)
        #self.count=0
        operator='kof'
        self.root=Tkinter.Tk().withdraw()
        self.filelist=filelist
        print('filelist',filelist)
        if not filelist:
            datafile=filedialog.askopenfilename(
                title=('Please select the PSICAM .l0a file'),
                initialdir = "Z:\\projects\\",
                filetypes=[('raw', '*.l0a' )])
        else:
            datafile=filelist
        base=os.path.basename(datafile)
        #outputfile_cal=datadir+base.split('.')[0]+'_cal.csv'   #outputfile
        output_dir = "Z:\\instruments-software-protocols\\PSICAM\\rho_file_archive\\transmittance_csvs\\"
        outputfile_cal = os.path.join(output_dir, base.split('.')[0]+'_cal.csv')
        ############################################        
        fcal=open(outputfile_cal, 'w')
        fcal.write('%%raw-file: %s\n'%datafile)        
        fp=open(datafile)
        z=fp.readlines()
        fp.close()
        ie=len(z)
        i=0
        
        while i<ie:
        #    if i>90:break
            zz=z[i]
        #    print(zz[:40])
            if 'wavelength:'in zz:
                wl_raw=np.array(zz.split(':')[1].split(), dtype='float')
                self.data.append(['date/time:','sample_names:','Temperature reference:','Temperature sample:', wl_raw])
                print(i+1,'No. wavelengths:', len(wl_raw))
            elif zz.startswith('%N'):
                print(i+1, zz[:40])
                fcal.write(zz)
            elif zz.startswith('%S'):
                print(i+1, zz[:40])
                fcal.write(zz)
            elif '_ref ' in zz:   ########################################
                iref=i
            elif 'acdom_sam' in zz:   ################################################
                isamp=i
                print(i+1,'-acdom_sam-----------compute transmittance---------ref:', iref+1)
                sample_spec=self.np_array(zz)
                ref_spec=self.np_array(z[iref])
                temp_sample=float(z[isamp].split('T=')[1].split()[0])
                salt_sample=float(z[isamp].split('S=')[1].split()[0])
                temp_ref=float(z[iref].split('T=')[1].split()[0])
                date_time=int(z[isamp].split(' ')[0])
                sample_name=str(z[isamp].split(' ')[2])
                results=self.compute_transmittance(GUI, sample_spec,  ref_spec, [], [], temp_sample, salt_sample, temp_ref, date_time, sample_name)
                #self.output(fcal, zz, abs)
            else:
                print('#no match',i+1, zz[:80])
        ############################################        
            i+=1
            try:
                zz=z[i]
            except:
                print('file end')

        #print(self.data,  len(self.data))
        ans=self.output(fcal)
        fcal.close()
        print('done')
        return ans, base, self.data
    
    #####################################################
if __name__=='__main__':
    GUI=()
    results=Run().run(GUI)
    
