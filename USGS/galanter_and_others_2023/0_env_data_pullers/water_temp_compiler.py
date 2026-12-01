# -*- coding: utf-8 -*-
"""
README
Authors: Amy Galanter <agalanter@usgs.gov>,
        Brendan McCarthy <bmccarthy@usgs.gov>,
         Andrew Halper <ashalper@usgs.gov>
==============================================================================

Purpose of script: to link water temperature data (from various sources)
to thermoelectric power plants locations. Water temperature data is a needed 
input to model thermoelectric water use using physics-based linked heat and 
water budgets. 

==============================================================================

Water temperature sources include:
    
1. Stream temperature estimates at the segment scale from the Stream Temperature
Network Model [SNTemp]. Methods documented within Hay and others (2023), data 
including stream segments and temperature estiamtes (seg_tave_070722_subset.csv) 
as well as the segment mapping (segment_mapping_gf_v11.shp) are included
within this data release.
* Useful note about how to parse the seg_tave_water_070722.csv into smaller 
chunks at the bottom of the comment section* 

2. Surface temperature from Great Lakes Surface Environmental Analysis 
(ACSPO GLSEA) available at 
https://coastwatch.glerl.noaa.gov/erddap/griddap/GLSEA_ACSPO_GCS.html?sst%

3. Sea Surface Temperatures from the National Oceanic and Atmospheric 
Administration available at: 
https://psl.noaa.gov/data/gridded/data.noaa.oisst.v2.highres.html

===============================================================================

Steps of the script are separated into cells that can be run individually so 
that inputs and outputs can be examined. 

Output of the script: annual comma separated files of water temperatures at 
thermoelectric plant locations using data from the 3 above sources.

===============================================================================
Note about latitude and longitude attributes:
    
Becuase latitude and longitude values are required to run the python scripts, 
latitude and longitude values interpolated from the centroid of each Hydrologic 
Unit Code 12 (HUC12, amy add reference here) have been populated in the `te_plants.csv` 
located in `1_model_inputs`. Note that these latitude and longitude values are different 
than those that were used to run the models, but USGS policy does not allow these attributes 
to be released to the public (policy listed below). Please note that the user could populate 
the latitude and longitude attributes in `te_plants.csv` with their own values, or could 
alternatively use the `importThermoEIA_1.0` R Package to import latitude and longitude 
values from the Energy Information Administration.  
 
USGS Policy: The USGS does note release precise locational information to any individuals 
or organizations outside the Federal Government, other than to cooperating state and local 
agencies, for identified water supply, wastewater, energy, and associated infrastructure, 
specifically the latitude and longitude of point locations for public water-supply intakes, 
wells, and springs; associated treatment works and treated water storage facilities; 
wastewater treatment works; thermoelectric and hydroelectric generating facilities; 
and any facility where there is a reasonable expectation that hazardous materials 
might be stored or processed. This includes latitude and longitude data obtained 
from cooperating agencies.

===============================================================================

References:
Hay, L.E., LaFontaine, J.H., Van Beusekom, A.E., Norton, P.A., Farmer, W.H., 
    Regan, R.S., Markstrom, S.L., and Dickinson, J.E., 2023, Parameter 
    estimation at the conterminous United States scale and streamflow routing 
    enhancements for the National Hydrologic Model application of the 
    Precipitation-Runoff Modeling System (NHM-PRMS): U.S. Geological Survey 
    Techniques and Methods, book 6, chap. B10, XX p., 
    https://doi.org/10.3133/tm6B10.

Reynolds, Richard W., Thomas M. Smith, Chunying Liu, Dudley B. Chelton, 
    Kenneth S. Casey, Michael G. Schlax, 2007: Daily High-Resolution-Blended 
    Analyses for Sea Surface Temperature. J. Climate, 20, 5473-5496. 

==============================================================================
* Useful note about how to parse the seg_tave_water_070722.csv into smaller 
chunks-- Thanks Andy Halper!*

This file can be parsed into smaller chunks by:

0. saving this condition in a .awk file (and modifying the dates you are
                                             interested in)
-----------------------------------------------------------
BEGIN {
    # data is CSV, so field separator is comma
    FS = ","
}
# header
NR == 1 {
    print $0
}

# date range (01-01-2008 thru 12-31-2020)
"2008-01-01" <= $1 && $1 <= "2020-12-31" {
    print $0
}
 
-----------------------------------------------------------

1. Running the below linux command 
awk -f seg_tave_water.awk seg_tave_water_070722.csv > seg_tave_water_070722_subset.csv
----------------------------------------------------------
"""
def compile_water_temps(plant_list, output_csv):
    # import the needed packages
    import os
    import numpy as np
    import pandas as pd

    # set up directories:
    wd= os.path.dirname(__file__) # where this script is located
    os.chdir(wd)
    # read in files
    plant_list = pd.read_csv(plant_list, dtype={'prms_id': str, 'huc_12': str})
    prms_list = plant_list['prms_id'].dropna().to_list() # prms_id links to sntemp
    # takes a while to read this in
    sntemp_df = pd.read_csv(os.path.join(wd, '..','1_model_inputs','seg_tave_water_070722_subset.csv'))
    # filter the sntemp data for the segments we chose near a thermoelectric plant
    # so we get all the rows (time steps) and only the columns that we are selecting
    # (the ones that are associated with a thermoelectric plant)

    sntemp_df.columns = sntemp_df.columns.str[1:] # remove leading blank space
    prms_list.insert(0, 'ate')
    sntemp_data = sntemp_df.loc[:, prms_list]
    sntemp_data.rename(columns = {'ate': 'Date'}, inplace = True)
    sntemp_data.set_index('Date', inplace = True)
    # data clean up
    # replace any daily values that are > 35 deg C or < 0 with NA
    sntemp_rev = sntemp_data.copy(deep = True)
    columns = sntemp_rev.columns.to_list()
    for c, col in enumerate(columns):
        sntemp_rev[col] = sntemp_rev[col].mask(sntemp_rev[col]>35, np.nan)
        sntemp_rev[col] = sntemp_rev[col].mask(sntemp_rev[col]<0, np.nan)
    # output monthly averages and link to thermoelectric plant locations
    sntemp_rev.reset_index(inplace = True)
    monthly = sntemp_rev.groupby(pd.PeriodIndex(sntemp_rev['Date'],
                                                freq = 'M')).mean()
    monthly.index = monthly.index.to_series().astype(str)
    monthly = monthly.T
    monthly.reset_index(inplace = True)
    monthly.rename(columns = {'index':'prms_id'}, inplace = True)
    monthly.drop_duplicates(inplace= True) # because some te plants have the same prms_id link
    #now link the plant with the sntemp data
    plants = plant_list[['prms_id', 'Plant.Code']]
    plants = plants[plants['prms_id'].notna()]
    sntemp_df = monthly.merge(plants, how = 'right', left_on = 'prms_id', right_on= 'prms_id')

    #Join the sntemp df with NOAA data]
    noaa_data = pd.read_csv(os.path.join(wd, '..', r'1_model_inputs\NOAA_SST_glsea_saline_wtemp.csv'))
    noaa_data['month'].mask(noaa_data['month'] < 10, '0' + noaa_data['month'].astype(str), inplace = True)
    noaa_data['month'] = noaa_data['month'].astype(str)
    noaa_data['date'] = noaa_data['year'].astype(str) + '-' + noaa_data['month'].astype(str)
    noaa_data.drop(columns = ['month', 'year'], inplace = True)
    noaa_data = noaa_data[['Plant.Code', 'date', 'w_tmp_C', 't_source']]

    # change format of sntemp_df to date as columns
    # move the Plant.Code col to the first col
    cols = sntemp_df.columns.tolist()
    cols = cols[-1:] + cols[:-1]
    sntemp_df = sntemp_df[cols]
    sntemp_df.drop(columns =['prms_id'], inplace = True)
    cols = sntemp_df.columns.to_list()
    value_vars = [i for i in cols if i != 'Plant.Code']
    sntemp_df = pd.melt(sntemp_df, id_vars=['Plant.Code'], value_vars=value_vars, ignore_index=False, var_name='date', value_name='w_tmp_C')
    sntemp_df['t_source'] = 'sntemp'
    sntemp_df['Plant.Code'] = sntemp_df['Plant.Code'].astype(int)

    # concatenate noaa data and sntemp data
    water_temps_df = pd.concat([noaa_data, sntemp_df], ignore_index = True)

    water_temps_df['eia_p_date'] = water_temps_df['Plant.Code'].astype(str) + '-' + water_temps_df['date']
    water_temps_df = water_temps_df.sort_values(by = ['Plant.Code','date'])
    water_temps_df.reset_index(inplace = True)
    #water_temps_df.drop(columns = 'index', inplace = True)
    water_temps_df = water_temps_df[['eia_p_date','w_tmp_C','t_source']]

    if output_csv:
        water_temps_df.to_csv(os.path.join('..','2_intermediate_data','water_temps_2008_2020.csv'), index=False)
        

    return water_temps_df
