# coding: utf-8
"""
README
author: Brendan McCarthy, bmccarthy@usgs.gov; Amy Galanter, agalanter@usgs.gov
===============================================================================
Purpose of the script: to pull environmental data needed to run FEWSR and TOWER models

Variables to pulled from gridMET by gridMET_puller:
- Air temp [dry bulb]
- Relative humidity [to calculate wet bulb temperature]
- Wind speed
- Grass reference ET [ to calculate open water evaporation]

Water temp compiler links water temperature data from various sources
to thermoelectric power plants locations. Water temperature data is a needed
input to the physics-based linked heat and water budgets.



"""

# Importing Packages
import os
import tkinter as tk
from tkinter import filedialog
import pandas as pd
import gridMET_puller as gmp
import water_temp_compiler as wt
from tkinter import Tk
from tkinter.filedialog import askopenfilename

# ------------------------------- Change User Inputs Below ------------------------------------------------#
"""
User Inputs Described:

yrs: Years as list [strings] to include for analysis. Can be any year in range 2008-2020. Can be set to 'All'
plant_list: csv that contains list of plants in a field titled 'prms_id'
output_csv: True or False, outputs intermediate files from gridMET_puller.py and water_temp_compiler.py

cd_dir: The monthlyCondenserDuty_2008-2020.csv file from the condenser duty data release (Gorman Sanisaca et al XXXX)

plant_list = themoelectric plants file [.csv]

output_csv = True/False. An argument for both gridMET_puller and water_temp_compiler, outputs intermediate
files as .csv if True

input_csv = True/False. Default is False. If True script will use an existing gridMET_env_input_2008_2020.csv 
file from a previous run of the pull_env_data.py script 

use_tkinter_inputs: allows user to use tkinter to select their inputs instead of modifying the script
"""

yrs = 'All'
plant_list = r'..\1_model_inputs\te_plants.csv'
cd_df = 'None'
output_csv = True
input_csv = False
use_tkinter_inputs = True

# ------------------------------- Do Not Modify Below This Line ---------------------------------------------#
if use_tkinter_inputs:

    # Create a Tkinter window
    window = tk.Tk()
    window.title("Withdrawal Consumption Estimates")

    # Define Buttons

    ## Condenser Duty
    condenser_duty_label = tk.Label(window,
                                    text="Please select the monthlyCondenserDuty_2008-2020.csv file from the "
                                         "condenser duty data release (Gorman Sanisaca et al 2023):")
    condenser_duty_label.pack()


    def select_file():
        global cd_df
        cd_df = filedialog.askopenfilename()


    cd_dir_button = tk.Button(window, text="Select Directory", command=select_file)
    cd_dir_button.pack()

    ## Close Button
    close_label = tk.Label(window, text='Close Selection Window:')
    close_label.pack()
    def close():
        window.destroy()

    close_button = tk.Button(window, text='Close', command=close)
    close_button.pack()

    # Run the Tkinter event loop
    window.mainloop()

# ------------------------------- Begin Pulling Env Data ----------------------------------#

if yrs == 'All':
    yrs = ['2008', '2009', '2010', '2011', '2012', '2013', '2014', '2015', '2016', '2017', '2018', '2019', '2020']

## Condenser Duty Results

cd_df = pd.read_csv(cd_df)

## define working directory
wd = os.path.dirname(__file__)
os.chdir(wd)

# Option to pull in env data from csv
if input_csv:
    gridMET_df = pd.read_csv(os.path.join('..','2_intermediate_data', 'gridMET_env_input_2008_2020.csv'))
    water_temps_df = pd.read_csv(os.path.join('..','2_intermediate_data','water_temps_2008_2020.csv'))
else:
    # Pulling environmental data
    ## Getting all years

    ## Pulling Data from gridMET
    print("Pulling data from gridMET")
    gridMET_df = gmp.gridMET_puller(yrs, output_csv)

    ## Compiling water temps
    print("Compiling water temperatures")
    water_temps_df = wt.compile_water_temps(plant_list, output_csv)

## Grabbing condenser duty results
print('Grabbing condenser duty results from condenser duty data release (Gorman Sanisaca et al 2023)')

# Merging environmental data with condenser duty results
cd_df['month'].mask(cd_df['month'].astype(int) < 10, '0' + cd_df['month'].astype(str), inplace=True)
cd_df['month'] = cd_df['month'].astype(str)
cd_df['eia_p_date'] = cd_df['Plant.Code'].astype(str) + '-' + cd_df['YEAR'].astype(str) + '-' + cd_df['month']

## Merging dataframes
env_vars = pd.DataFrame.merge(gridMET_df,water_temps_df,  how='outer', left_on='eia_p_date',
                                right_on='eia_p_date', indicator=True)

#clean up env_varsdf
env_vars.drop(columns = ['month','_merge'], inplace = True)

# merge env_vars with the cd data frame
cd_env = pd.DataFrame.merge(cd_df, env_vars, how = 'left', left_on ='eia_p_date',
                            right_on = 'eia_p_date')

cd_env.drop(columns = ['eia_p_date', ], inplace = True)
cd_env.rename(columns = {'condenserDuty': 'CD_MMBtu','w_tmp_C':'WT_C',
                         'db_tmp_C':'DB_C', 'wb_tmp_C':'WB_C', 'wnd_spd_mph':'WS_mph',
                         'Plant.Code_x':'Plant.Code','owtr_et_in': 'EV_in'}, inplace = True)

# add in variables from te_plants.csv
te_df = pd.read_csv(os.path.join(wd,'..', r'1_model_inputs\\te_plants.csv'),
                    dtype={'prms_id': str, 'huc_12': str})
cd_env = cd_env.merge(te_df, left_on = 'Plant.Code', right_on = 'Plant.Code')

# re-order columns and only keep the needed columns
cd_env = cd_env[['Plant.Code', 'cooling', 'percentAllocation', 'month', 'CD_MMBtu',
       'YEAR','DB_C', 'WB_C', 'WS_mph', 'WT_C','EV_in', 't_source', 'water_source', 
       'gsf_v11_id', 'prms_id']]

## Outputting environmental and condenser dury data
cd_env.to_csv(os.path.join(wd,'..', '2_intermediate_data' ,'cd_env_2008-2020.csv'), index = False)



