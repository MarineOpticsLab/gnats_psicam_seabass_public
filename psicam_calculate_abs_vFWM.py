#!/usr/bin/env python
# -*- coding: UTF-8 -*-.

"""
October-2024

This is the same as the batch processing developed for CHALKY. This will mostly process single files at a time.

Can we merge them together to go right from raw to abs?
"""

import sys,  os, time
import numpy as np
from scipy.optimize import fmin
from scipy import interpolate
import easygui
if sys.version_info.major==3: #This might not be needed, checks python version for TKinter whatever.
    import tkinter as Tkinter
    from tkinter import ttk, filedialog,  messagebox,  simpledialog
    p2=False

#Set your directory to the git repo
repo_dir = 'your/directory/'
os.chdir(repo_dir)
import psicam_consolidate_raw_function_vFWM as consolidate
    
#Load in the only .ini file we have for the PSICAM
psicam_ini_file  = os.path.join(repo_dir, "psicam_fw102c_avantes_2207581U1_2025_corrections.ini")
#Use the following line to use the water coeffecient file that contains only zeros, to remove any temperature or salinity corrections.
#psicam_ini_file  = "Z:\\instruments-software-protocols\\PSICAM\\psicam_v1\\psicam_fw102c_avantes_2207581U1_zeros.ini"


#%% Load in a rho file, from the archives!                
rho_file  =  easygui.fileopenbox(title  =  "Current Rho file",  filetypes  =  ["*.xlsx"])


#%% Consolidate data raw to loa

valid_files = consolidate.process_raw_file()

#%% Get output directory from input

output_dir = output_dir  = os.path.dirname(valid_files) + '\\'
#%% Scan for files in a directory
#Create blank file vector
#valid_files  =  easygui.fileopenbox(title = "Pick your .l0a file!", default = "")

#%% Original
    
#workdir = os.path.dirname(os.path.abspath(__file__))
#datadir = workdir + '/data/'    


class Record():
    """dummy class for creating records
    usage: 
        name = Record()
        name.item = 0
    """
    pass

class Run(object):
    
    def read_constants(self, fn = 'psicam.ini'):
        psicam = Record()
        fp = open(fn)
        z = fp.readlines()
        fp.close()
        constants = {}
        for zz in z:
            if zz.startswith('%'): continue
            zs = zz.rstrip().split('=')
            if len(zs)<2: continue
            zs1 = zs[1].split('%')
            constants[zs[0]] = zs1[0].strip()
        (lwl, incr,uwl) = map(float, constants['xi'].split(':'))
        psicam.xi = np.arange(lwl, uwl + incr, incr) 
        psicam.flkorr_range = constants['fluorkorr']
        psicam.fl_lwl, psicam.fl_uwl = map(int, constants['fluorkorr'].split(':'))
        psicam.radius = float(constants['radius'])
        psicam.radius0 = float(constants['radius0'])
        waterabsfile = constants['waterabsfile']
        rhofile = constants['rhofile']
        rhofile = os.path.join(os.path.dirname(fn), rhofile)
        psicam.rho,  psicam.rhofile = self.read_rho(rhofile, psicam.xi)    
        waterabsfile = os.path.join(os.path.dirname(fn), waterabsfile)   
        psicam.abs_wass,psicam.temp_koeff, psicam.salt_koeff = self.read_waterabs(waterabsfile,  psicam.xi)
        return psicam
        
    def read_rho(self, fn,  xi):
        if not self.filelist:
            fn = rho_file
        else:
        #self.root.update()
            fn = rho_file
        fp = open(fn)
        z = fp.readlines()
        fp.close()
        rho = []
        wl = []
        for zz in z:
            if zz.strip():
                zs = zz.split()
                rho.append(zs[1])
                wl.append(zs[0])
        f = interpolate.interp1d(np.array(wl,dtype = float),  np.array(rho, dtype = float))
        rho  =  f(xi) 
        #print(rho)
        return rho,  fn
        
    def read_waterabs(self, fn,  xi):
        fp = open(fn,'r')
        z = fp.readlines()
        fp.close()
        abs_wass = []
        temp_koeff = []
        salt_koeff = []
        wl = []
        for zz in z:
            if zz.startswith('%') : continue
            zs = zz.split()
            wl.append(zs[0])
            abs_wass.append(zs[1])
            temp_koeff.append(zs[2])
            salt_koeff.append(zs[3])   
        f = interpolate.interp1d(np.array(wl,dtype = float),  np.array(abs_wass, dtype = float))
        abs_wass  =  f(xi) 
        f = interpolate.interp1d(np.array(wl,dtype = float),  np.array(temp_koeff, dtype = float))
        temp_koeff  =  f(xi) 
        f = interpolate.interp1d(np.array(wl,dtype = float),  np.array(salt_koeff, dtype = float))
        salt_koeff  =  f(xi) 
        return abs_wass, temp_koeff, salt_koeff    
        
    def compute_abs(self, GUI, psicam, 
                    sample_spec,  mq_spec, sample_spec_fluo, mq_spec_fluo, 
                    temp_sample, salt_sample, temp_ref):
    
        def absfunc(a,T,rho,Psaref,radius0,aref,radius):
            Psa = (1-np.exp(-2*a*radius)*(2*a*radius + 1))/(2*a**2*radius**2)
            tguess = np.exp(-radius0*(a-aref))*(1-rho*Psaref)/(1-rho*Psa)*Psa/Psaref
            diff = (T-tguess)**2
            return diff
    
        _transm = sample_spec/mq_spec   
        if len(sample_spec_fluo):   #not  0
            abs_photon = np.sum(mq_spec-sample_spec)
            abs_photon_fluor = np.sum(mq_spec_fluo - sample_spec_fluo)        
            ratio =  abs_photon/abs_photon_fluor  +  0.1
            fluor_korr = (sample_spec_fluo - mq_spec_fluo*_transm)*ratio
            from_index = int(np.argwhere(psicam.xi == psicam.fl_lwl)[0])    #nm
            fluor_korr = fluor_korr-fluor_korr[from_index]    #hochschieben
            fluor_korr[:from_index] = 0   #set fluor_korr<600nm to 0
            to_index = int(np.argwhere(psicam.xi == psicam.fl_uwl)[0])  #nm
            fluor_korr[to_index:] = 0  #set fluor_korr>700nm to 0
            _transm = (sample_spec-fluor_korr)/mq_spec
    
        abs_wass_sample = psicam.abs_wass + (temp_sample-20.1)*psicam.temp_koeff + salt_sample*psicam.salt_koeff
        abs_wass_ref = psicam.abs_wass + (temp_ref-20.1)*psicam.temp_koeff
        abr =  psicam.radius * abs_wass_ref
        abr0 =  psicam.radius0 * abs_wass_ref
        Psab = (1-np.exp(-2*abr)*(2*abr + 1))/(2*abr**2)    
        abs_sample = np.zeros(len(psicam.xi))
        je = len(psicam.xi)
    
        for j in range(je):
            _Psaref = Psab[j]
            _aref = abs_wass_ref[j]
            _aguess = psicam.abs_wass[j]
    #Nelder-Mead Simplex algorithm from scipy
            x  = fmin(absfunc,  _aguess, args = (_transm[j],psicam.rho[j],_Psaref,psicam.radius0,_aref,psicam.radius),  disp = False)
            abs_sample[j] = x -abs_wass_sample[j]
        if abs_sample[0]>200:
            print(' ==  ==  ==  ==  ==  ==  = ERROR in compute_abs ==  ==  ==  ==  ==  ==  ==  ==  ==  ==  ==  ==  ==  ==  ==  = ')
        else:
            if self.plotting:
                GUI.plotarea2.plot(psicam.xi, abs_sample,'g', linewidth = 1.0)
                GUI.canvas1.draw()
                GUI.root.update()
        return abs_sample
        
    def np_array(self, ar):
        return np.array(ar.split('[ms]=')[1].split()[1:], dtype = float)
        
    def output(self, fpw, zz, spec):
        zs = zz.split()
        fpw.write('%s %s %s %s %s'%tuple(zs[:5]))
        for sp in spec:
            fpw.write(' %.5f'%sp)
        fpw.write('\n')
    ############################################################################################################
    
    def run(self, GUI, plotting, filelist = ()):
        #print("filelist", filelist)
        self.plotting = plotting
        operator = 'FWM'
        self.root = Tkinter.Tk().withdraw()
        self.filelist = filelist
        
        datafile = filelist
        fm = psicam_ini_file
        inifile = os.path.basename(fm)
        psicam = self.read_constants(fn = psicam_ini_file)
        base = os.path.basename(datafile)
        outputfile_atot = output_dir + base.split('.')[0] + '_atot.abs'   #outputfile
        outputfile_acdom = output_dir + base.split('.')[0] + '_acdom.abs'   #outputfile
        ############################################        
        fatot = open(outputfile_atot, 'w')
        facdom = open(outputfile_acdom, 'w')
        fatot.write('%%raw-file: %s\n'%datafile)
        facdom.write('%%raw-file: %s\n'%datafile)
        fatot.write('%%ini-file: %s\n'%(inifile))
        facdom.write('%%ini-file: %s\n'%(inifile))
        fatot.write('%%rho-file: %s\n'%psicam.rhofile)
        facdom.write('%%rho-file: %s\n'%psicam.rhofile)
        fatot.write('%%operator: %s\n'%operator)
        facdom.write('%%operator: %s\n'%operator)
        fatot.write('%date/time sample sampleNr Temp Sal')
        facdom.write('%date/time sample sampleNr Temp Sal')
        for xi in psicam.xi:
            fatot.write(' %.1f'%xi)
            facdom.write(' %.1f'%xi)
        fatot.write('\n')
        facdom.write('\n')
        
        fp = open(datafile)
        z = fp.readlines()
        fp.close()
        ie = len(z)
        i = 0
        
        while i<ie:
        #    if i>90:break
            zz = z[i]
        #    print(zz[:40])
            if 'wavelengths'in zz:
                psicam.wl_raw = np.array(zz.split(':')[1].split(), dtype = 'float')
                #print(i + 1,'No. wavelengths:', len(psicam.wl_raw))
            elif zz.startswith('%N'):
                #print(i + 1, zz[:40])
                fatot.write(zz)
                facdom.write(zz)
            elif zz.startswith('%S'):
                #print(i + 1, zz[:40])
                fatot.write(zz)
                facdom.write(zz)
            elif '_ref ' in zz:   ########################################
                iref = i
            elif 'acdom_sam' in zz:   ################################################
                isamp = i
                #print(i + 1,'-acdom_sam-----------compute absorption---------ref:', iref + 1)
                sample_spec = self.np_array(zz)
                ref_spec = self.np_array(z[iref])
                temp_sample = float(z[isamp].split('T=')[1].split()[0])
                salt_sample = float(z[isamp].split('S=')[1].split()[0])
                temp_ref = float(z[iref].split('T=')[1].split()[0])
                abs = self.compute_abs(GUI, psicam, sample_spec,  ref_spec, [], [], temp_sample, salt_sample, temp_ref)
                self.output(facdom, zz, abs)
                try:
                    jref = i + 1
                    while not '_ref ' in z[jref]: 
                        jref += 1
                    #print(i + 1,'-acdom_sam-----------compute absorption---------ref:', jref + 1)
                    ref_spec = self.np_array(z[jref])#-0.6 ###############stray light counts/inttime
                    temp_ref = float(z[jref].split('T=')[1].split()[0])
                    abs = self.compute_abs(GUI, psicam, sample_spec,  ref_spec, [], [], temp_sample, salt_sample, temp_ref)
                    self.output(facdom, zz, abs)

                except IndexError:
                    pass
            elif 'atot_ref_fluo' in zz:    ####################################
                iref_fluo = i
            elif 'atot_sam_fluo' in zz:   ######################################## 
                sample_spec_fluo = self.np_array(zz)
                #print(i + 1,'-atot_sam_fluo--compute absorption--ref:' ,  iref + 1, 'sample:', isamp + 1, 'ref_fluo:', iref_fluo + 1 ) 
                sample_spec = self.np_array(z[isamp])
                ref_spec = self.np_array(z[iref])
                sample_spec_fluo = self.np_array(zz)
                ref_spec_fluo = self.np_array(z[iref_fluo])
                temp_sample = float(z[isamp].split('T=')[1].split()[0])
                salt_sample = float(z[isamp].split('S=')[1].split()[0])
                temp_ref = float(z[iref].split('T=')[1].split()[0])
                abs = self.compute_abs(GUI, psicam, sample_spec,  ref_spec, sample_spec_fluo, ref_spec_fluo, temp_sample, salt_sample, temp_ref)
                self.output(fatot, zz, abs)
                try:
                    jref = i + 1
                    while not '_ref ' in z[jref]: 
                        jref += 1
                    jref_fluo = i + 1
                    while not '_ref_fluo' in z[jref_fluo]: 
                        jref_fluo += 1
                    ref_spec = self.np_array(z[jref])
                    ref_spec_fluo = self.np_array(z[jref_fluo])
                    temp_ref = float(z[jref].split('T=')[1].split()[0])
                    #print(i + 1,'-atot_sam_fluo--compute absorption--ref:' ,  jref + 1, 'sample:', isamp + 1, 'ref_fluo:', jref_fluo + 1)
                    abs = self.compute_abs(GUI,psicam, sample_spec,  ref_spec, sample_spec_fluo, ref_spec_fluo, temp_sample, salt_sample, temp_ref)
                    self.output(fatot, zz, abs)
    #                break
                except IndexError:
                    pass
            elif 'atot_sam' in zz:    #############################################
                isamp = i
            else:
                pass
                #print('#no match',i + 1, zz[:80])
        ############################################        
            i += 1
            try:
                zz = z[i]
            except:
                pass
                #print('file end')
        fatot.close()
        facdom.close()
        print('done')
        return True
    
    #####################################################
    
    #%% Run it?

GUI=()
try:
        print(valid_files)
        Run().run(GUI, plotting = False, filelist = valid_files)

except Exception as e:
    print(f"You got an error in: {valid_files}, {e}")
        
