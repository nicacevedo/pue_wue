#!/usr/bin/env python
# coding: utf-8
"""README
Authors: Amy Galanter <agalanter@usgs.gov>,
        Brendan McCarthy <bmccarthy@usgs.gov>,
         Andrew Halper <ashalper@usgs.gov>
===============================================================================
Purpose: pull gridMET data near thermoelectric power plant (TE)
         locations using nearest neighbor.

Variables to pull from gridMET:
- Air temp. [dry-bulb];
- relative humidity [to calculate wet-bulb temperature];
- wind speed;
- grass reference evapotranspiration (ET) [to calculate open water
  evaporation].
===============================================================================
Method:
- Build a link (using date and parameters of interest) to the
  non-aggregated server (thredds.northwestknowledge.net);
- use nearest neighbor to pull data by TE location;
- Some processing required:
  - calculate averages (gridMET has max. and min. but physical
    model uses avg.);
  - calculate wet-bulb (from by dry-bulb [air temp] and relative humidity)
    equation 1 from Stull (2011)
  - Process ET:
    - multiply reference evapotraspiration (grass) by 1.05 to get a
      value for open water evaporation from a shallow body of water
      (Allen, 1998) - pg. 114 references Open Water < 2 m depth.

===============================================================================
References:

Climatology Lab, 2023, gridMET,
https://www.climatologylab.org/gridmet.html.

Stull, R., 2011, Wet-Bulb Temperature from Relative Humidity and Air
    Temperature, *Journal of Applied Meteorology and Climatology*,
    50(11), 2267-2269, https://doi.org/10.1175/JAMC-D-11-0143.1

Allen, Richard G. and others, 1998, FAO Irrigation and Drainage Paper
    No. 56, Food and Agriculture Organization of the United
    Nations, Rome, 56.97: e15,
    http://www.climasouth.eu/sites/default/files/FAO%2056.pdf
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

"""
# In[step 0 - import the needed packages]:

import os
import pandas as pd
import xarray as xr
import numpy as np
import logging

# In [step 1 - define functions and variables]:
#
# A function that calculates wet-bulb using temperature (in degrees
# Celsius) and relative humidity (in percent) as inputs. Equation 1
# from Stull (2011)

def calc_w_bulb(T, RH):
    """
    Author: Amy Galanter <agalanter@usgs.gov>

    Calculates wet-bulb temperature using method from Stull, R., 2011
    :param T: temperature (degrees Celsius)
    :param RH: relative humidity (in percent)
    :return: wet-bulb temperature
    """

    a = T*np.arctan(0.151977*np.power((RH + 8.313659),(1/2)))
    b = np.arctan(T + RH) - np.arctan(RH - 1.676331)
    c = 0.00391838*(np.power(RH,(3/2)))*np.arctan(0.023101*RH) - 4.686035

    Tw = a + b + c

    return Tw

# testing function using values from equation 1 Stull (2011),
# using T = 20 and RH = 50, wet-bulb temp. (degrees Celsius) should be
# 13.699341968988136
test_wb = calc_w_bulb(20, 50)
if test_wb != 13.699341968988136:
    print('something went wrong wtih wet-bulb equation')

def gridMET_puller(yrs, output_csv = False):
    """
    Author: Amy Galanter <agalanter@usgs.gov>

     Pulls gridMET data near thermoelectric power plant locations
     using nearest neighbor.

     Variables pulled from gridMET:
        - Air temp. [dry bulb]
        - Relative humidity [to calculate wet-bulb temperature]
        - Wind speed
        - Grass reference ET [to calculate open water evaporation]

    :param yrs: list of years. Can be any value from 2008-2020
                formatted as strings. 'All' returns all years from
                2008-2020
    :return: dataframe of the pulled gridMET variables
    """

    # Importing Libraries
    import os
    import pandas as pd
    import xarray as xr
    import numpy as np

    # Formatting User Inputs

    ## Setting up directories
    wd = os.path.dirname(__file__) # where this script is located
    os.chdir(wd)

    ## unit conversions
    m_s_to_mph = 60*60/1609.344
    mm_to_inch = 1/25.4

    """
    read in the te_plants file, for testing purposes you can just run the code 
    for the first 5 plants by uncommenting line 154 since 
    the number of plants in the te_plants.csv takes a while (many hours).
    """
    te_df = pd.read_csv(os.path.join(wd,'..', r'1_model_inputs\te_plants.csv'))
    lst_of_plants = te_df.loc[:,'Plant.Code']
    #lst_of_plants = lst_of_plants[0:5] # for testing purposes
    
    """
    # Set up loops for fetching from gridMET
    gridMET link is built using the variable [vars], datahandle [dh]
    and base link
    [dirPath] (Climatology lab, 2023)
    """
    lst_of_vars = ['rmax/rmax', 'rmin/rmin', 'tmmn/tmmn','tmmx/tmmx',
                   'vs/vs', 'pet/pet']
    lst_of_dh = ['relative_humidity', 'relative_humidity',
                 'air_temperature', 'air_temperature', 'wind_speed',
                 'potential_evapotranspiration']

    dirPath='http://thredds.northwestknowledge.net:8080'

    """
    # fetch from gridMET
    fetch the data from gridMET using two loops - one for variables
    and one for plants; this takes some time.

    ds is an xarray
    Thank you to McDonald et al (2022) for figuring out how to fetch
    using xarray.y
    """

    for y, yr in enumerate(yrs):

        for i, val in enumerate(lst_of_vars):
            fileName = '/thredds/dodsC/MET/' + val + '_' + yr + '.nc'
            fullfilename= dirPath+fileName
            print(fullfilename)
            fullfilename= dirPath+fileName
            ds = xr.open_dataset(fullfilename)
            print(ds, flush =True)
            lathandle=ds['lat']
            lonhandle=ds['lon']
            timehandle=ds['day']
            datahandle = ds[lst_of_dh[i]]
            crshandle=ds['crs']
            ts = datahandle.sizes
            print(type(ts), flush=True)
            print(ts['day'], flush=True)
            dayshape = ts['day']
            Lonshape = ts['lon']
            Latshape = ts['lat']
            var = (ds[lst_of_dh[i]])

            for j, plant in enumerate(lst_of_plants):
                var1 = var.sel(lat = te_df.loc[j,'latitude'] ,
                               lon = te_df.loc[j,'longitude'] ,
                               method = 'nearest')
                var_df1 = xr.DataArray.to_dataframe(var1)
                var_df1 = var_df1.drop(['lat', 'lon'], axis = 1)
                var_df1['Plant.Code'] = te_df.loc[j,'Plant.Code']
                if j == 0:
                    plants_df = var_df1.copy(deep=True)
                else:
                    plants_df = pd.concat([plants_df, var_df1])

            # create a new column, EIA_P_DATE combining the plant and
            # the date
            plants_df.reset_index(inplace=True)
            plants_df['eia_p_date'] = plants_df['Plant.Code'].astype(str) + "-" + plants_df['day'].astype(str)
            plants_df.drop(columns =['day', 'Plant.Code'], inplace = True)
            plants_df.rename({lst_of_dh[i]: val}, axis =1, inplace = True)

            if i == 0:
                final_df = plants_df.copy(deep=True)
            else:
                final_df = final_df.merge(plants_df, left_on = 'eia_p_date', right_on =
                                          'eia_p_date')
            print("var " + str(i) + " out of 6" + " variables = " + val)

        if y == 0:
            final_df_concat = final_df.copy(deep = True)
        else:
            final_df_concat = pd.concat([final_df_concat, final_df])
        print("year " + str(yr) + " is complete")

    # Data Clean-up

    ## re-order columns
    final_df_concat = final_df_concat[['eia_p_date','rmax/rmax','rmin/rmin',
                                       'tmmn/tmmn', 'tmmx/tmmx','vs/vs', 'pet/pet']]

    ## calculate averages from min. and max.
    rh = final_df_concat.loc[:,'rmax/rmax':'rmin/rmin']
    final_df_concat['rh_avg'] = rh.mean(axis = 1)
    temp = final_df_concat.loc[:,'tmmn/tmmn':'tmmx/tmmx']
    temp = temp.mean(axis = 1)
    ## convert temp. to Celsius
    final_df_concat['db_tmp_C'] = temp - 273.15
    # calculate open water evaporation from grass evapotransipriation
    # (Allen, 1998)
    final_df_concat['open_wtr_et_mm'] = final_df_concat['pet/pet']*1.05

    ## calculate wet-bulb
    T = final_df_concat['db_tmp_C']
    RH = final_df_concat['rh_avg']
    final_df_concat['wb_tmp_C'] = calc_w_bulb(T, RH)

    ## convert windspeed units from m/s to mph
    final_df_concat['wnd_spd_mph'] = final_df_concat['vs/vs']*m_s_to_mph

    ## convert open water ET units from mm to inches
    final_df_concat['owtr_et_in'] = final_df_concat['open_wtr_et_mm']*mm_to_inch

    # Output with monthly averages:

    ## drop unnecessary columns
    final_df_concat.drop(columns = ['rmax/rmax', 'rmin/rmin',
                                    'tmmn/tmmn', 'tmmx/tmmx',
                                    'vs/vs', 'pet/pet', 'rh_avg',
                                    'open_wtr_et_mm'], inplace = True)

    # indexes to create columns for month, year, and Plant.Code are
    # referenced from the end (i.e., negatives) because the number of
    # characters for the EIA number changes (increased from single
    # digit to multiple digits)
    final_df_concat['month'] = \
        final_df_concat['eia_p_date'].astype(str).str[-5:-3]
    final_df_concat['year'] = \
        final_df_concat['eia_p_date'].astype(str).str[-10:-6]
    final_df_concat['Plant.Code'] = \
        final_df_concat['eia_p_date'].astype(str).str[0:-11]
    final_df_concat['Plant.Code'] = \
        final_df_concat['Plant.Code'].astype('int64')
    monthly = pd.pivot_table(final_df_concat,
                             index = ['Plant.Code', 'month', 'year'],
                             aggfunc = np.mean)
    monthly.reset_index(inplace=True)
    monthly['date'] = \
        monthly['month'].astype(str) + '-15-' + monthly['year'].astype(str)
    monthly['date'] = monthly['date'].astype('datetime64[ns]')
    monthly['eia_p_date'] = \
        monthly['Plant.Code'].astype(str) + '-' + \
        monthly['year'].astype(str) + '-' + monthly['month'].astype(str)
    monthly = monthly[['eia_p_date','Plant.Code','month','db_tmp_C', 'wb_tmp_C','wnd_spd_mph', 'owtr_et_in']]
    # Output as dataframe
    if output_csv:
        monthly.to_csv(r'..\2_intermediate_data\gridMET_env_input_2008_2020.csv')

    return monthly[['eia_p_date','Plant.Code','month','db_tmp_C', 'wb_tmp_C',
                    'wnd_spd_mph', 'owtr_et_in']]
