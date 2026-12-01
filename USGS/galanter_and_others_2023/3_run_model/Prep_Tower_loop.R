#This software is preliminary or provisional and is subject to revision. It is being provided to meet
#the need for timely best science. The software has not received final approval by the U.S. Geological
#Survey (USGS). No warranty, expressed or implied, is made by the USGS or the U.S. Government as to the
#functionality of the software and related material nor shall the fact of release constitute any such
#warranty. The software is provided on the condition that neither the USGS nor the U.S. Government shall
#be held liable for any damages resulting from the authorized or unauthorized use of the software.

##################################################
## Script purpose:  prepare input files for the tower model from the Condenser duty model 
##                outputs that have been joined to the environmental variables.
## Date: 02/16/2023
## Author: See data release authors (https://doi.org/10.5066/P9ZE2FVM)
## RequiredLibraries : dplyr
##################################################

# User Inputs --------------------------------
nwT = 30.49 # Natural Water Temperature, a design characteristic for the Tower Model
# --------------------------------------------

# install.packages("dplyr")

library(dplyr)

#read in the tower design info again and keep the data
Tower.design.char <-
  read.csv(
    file.path(wd, "1_model_inputs", "TOWERmodelPlantChar.csv"),
    header = T,
    stringsAsFactors = F
  )
names(Tower.design.char)

te_plants <- 
  read.csv(
    file.path(wd, "1_model_inputs", "te_plants.csv"),
    header = T,
    stringsAsFactors = F
  )
names(te_plants)



#Select required columns 
Tower.design.char <- full_join(te_plants, Tower.design.char, by = "Plant.Code") %>%
  select(Plant.Code, elev_ft, pond_acres, Tdb, Twb)

### loop over the condenser duty data files for each year
years <- 2008:2020


months <- c(
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December"
)

tower_input <- list()

for (i in 1:length(years)) {
  year.i <- years[i]
  print(year.i)
  # read in condenser duty and environmental data
  CD_data.i <- tower_inputs[[i]]
  tower.input <-
    CD_data.i %>% dplyr::filter(cooling == "tower") #check that column name is cooling
  tower.input1 <-
    dplyr::left_join(tower.input,
                     Tower.design.char,
                     by = c("Plant.Code"))
  tower.input1 <- tower.input1 %>% dplyr::mutate(nwT = nwT)
  
  final_tower_input <-
    tower.input1 %>% dplyr::select(
      Plant.Code,
      elev_ft,
      pond_acres,
      percentAllocation,
      contains("CD_"),
      contains("DB_"),
      contains("WB_"),
      contains("WT_"),
      contains("WS_"),
      Tdb,
      Twb,
      nwT
    )
  
  #double check no columns without first three letters of month (i.e WT_multsrc)
  towerData <-
    final_tower_input %>% dplyr::select(
      contains("CD_"),
      contains("DB_"),
      contains("WB_"),
      contains("WT_"),
      contains("WS_")
    )
  towerData <-
    towerData %>% dplyr::select(matches(substr(tolower(months), 1, 3)))
  #split non data columns
  final_tower_input <-
    final_tower_input %>% dplyr::select(Plant.Code,
                                        elev_ft,
                                        pond_acres,
                                        percentAllocation,
                                        Tdb,
                                        Twb,
                                        nwT)
  #put it back together
  final_tower_input <- cbind(final_tower_input, towerData)
  #organize in correct order
  final_tower_input <-
    final_tower_input %>% dplyr::select(
      Plant.Code,
      elev_ft,
      pond_acres,
      percentAllocation,
      contains("CD_"),
      contains("DB_"),
      contains("WB_"),
      contains("WT_"),
      contains("WS_"),
      Tdb,
      Twb,
      nwT
    )
  
  final_tower_input <-
    final_tower_input[!duplicated(final_tower_input), ]
  
  tower_input[[i]] <- final_tower_input
  names(tower_input)[i] <- paste0(years[i], "_Tower_input")
  
}


