#This software is preliminary or provisional and is subject to revision. It is being provided to meet
#the need for timely best science. The software has not received final approval by the U.S. Geological
#Survey (USGS). No warranty, expressed or implied, is made by the USGS or the U.S. Government as to the
#functionality of the software and related material nor shall the fact of release constitute any such
#warranty. The software is provided on the condition that neither the USGS nor the U.S. Government shall
#be held liable for any damages resulting from the authorized or unauthorized use of the software.

##################################################
## Script purpose: prepare input files for the fewsr model from the Condenser duty model 
##                  outputs that have been joined to the environmental variables.
## Date: 02/16/2023
## Author: See data release authors (https://doi.org/10.5066/P9ZE2FVM)
## RequiredLibraries : dplyr
##################################################

# install.packages("dplyr")

library(dplyr)

#read in plant pond elevation info to join to CD data
plant_pond_info <-
  read.csv(
    file.path(wd, "1_model_inputs", "te_plants.csv"),
    header = T,
    stringsAsFactors = F
  )
plant_pond_info <- plant_pond_info[!duplicated(plant_pond_info), ]

### the fewsr prep function, selects by cooling type, joins to pond info, and changes column names
fewsr_prep <- function(dfout) {
  dfout <- dfout %>% dplyr::filter(!is.na(Plant.Code))
  #reformat Plant.Code to concat PLant.Code^cooling^percentAllocation
  dfout$Plant.Code <-
    paste(dfout$Plant.Code,
          dfout$cooling,
          dfout$percentAllocation,
          sep = "^")
  #get columns for FEWSR
  dfout <- dfout %>% dplyr::select(
    Plant.Code,
    elev_ft,
    pond_acres,
    contains("CD_"),
    contains("DB_"),
    contains("WB_"),
    contains("WT_"),
    contains("WS_"),
    contains("NatEV_")
  )
  #double check no columns without first three letters of month (i.e WT_multsrc)
  dfoutData <-
    dfout %>% dplyr::select(
      contains("CD_"),
      contains("DB_"),
      contains("WB_"),
      contains("WT_"),
      contains("WS_"),
      contains("NatEV_")
    )
  dfoutData <-
    dfoutData %>% dplyr::select(matches(substr(tolower(months), 1, 3)))
  #split non data columns
  dfout <- dfout %>% dplyr::select(Plant.Code, elev_ft, pond_acres)
  #put it back together
  dfout <- cbind(dfout, dfoutData)
  #organize in correct order
  dfout <- dfout %>% dplyr::select(
    Plant.Code,
    elev_ft,
    pond_acres,
    contains("CD_"),
    contains("DB_"),
    contains("WB_"),
    contains("WT_"),
    contains("WS_"),
    contains("NatEV_")
  )
  #remove NA rows
  dfout <- dfout %>% dplyr::filter(!is.na(Plant.Code))
  names(dfout)[1] <- "Plant ID"
  return(dfout)
}

writeCSVheader <- function(dfout, type, outPath) {
  line1 <- t(matrix(
    c(
      "User description of input file for big lakes",
      rep(NA, 4),
      "Note: The minimum heat loading and input wind coefficient values should be on Row 4",
      rep(NA, 69)
    )
  ))
  line2 <- t(matrix(
    c(
      NA,
      "Input wind function coefficients",
      rep(NA, 3),
      "Note: The input data (Plant ID, Elevation, etc.) should  begin on Row 7",
      rep(NA, 69)
    )
  ))
  line3 <-
    t(matrix(c(
      "Minimum heat loading", "a", "b", "c", rep(NA, 71)
    )))
  line5 <-
    t(matrix(
      c(
        "Plant Characteristics",
        NA,
        NA,
        "Added heat load (MMBtu)",
        rep(NA, 11),
        "Dry bulb air temperature Ta (oC)",
        rep(NA, 11),
        "Wet bulb air temperature Twb (oC)",
        rep(NA, 11),
        "Natural water temperature  T (oC)",
        rep(NA, 11),
        "Wind speed at 2m W (mph)",
        rep(NA, 23)
      )
    ))
  if (type == "lake" | type == "OS") {
    line4 <-
      t(matrix(
        c(
          0.1,
          1.04,
          1.05,
          0,
          "lake",
          "Webster and Sherman, 1995",
          rep(NA, 69)
        )
      ))
  } else if (type == "river") {
    line4 <-
      t(matrix(
        c(
          0.2,
          2.96,
          0.64,
          0,
          "stream",
          "Gulliver and Stefan, 1986",
          rep(NA, 69)
        )
      ))
  } else{
    #pond
    line4 <-
      t(matrix(
        c(
          0.1,
          2.465993817,
          0,
          0.123395469,
          "cooling ponds",
          "Brady and others, 1969",
          rep(NA, 69)
        )
      ))
  }
  
  dfout_headed <-
    data.frame(rbind(
      line1,
      line2,
      line3,
      line4,
      line5,
      names(dfout),
      as.matrix(dfout)
    ))
  names(dfout_headed) <- paste0("X", 1:75)
  
  return(dfout_headed)
  
}


#set it up to loop the fewsr function over a file for each year and save a file for each year
years <- (2008:2020)
#i = 8 test for year 2015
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

FEWS_inputs <- list()

#loop through years
for (i in 1:length(years)) {
  year.i <- years[i]
  print(year.i)
  #read in the condenser duty data, run the fewsr_prep function, and save to files for each year
  CD_data.i <- fewsr_inputs[[i]]
  
  #set filter/naming variables
  fileNames <- c("Big_Lake", "Pond", "River", "Saline")
  types <- c("lake", "pond", "river", "OS")
  
  #loop through types
  for (t in types) {
    #subset by cooling
    eval(parse(text = paste0(
      "df<-CD_data.i %>% dplyr::filter(cooling == '", t, "')"
    )))
    #add pond_info
    df <- dplyr::left_join(df, plant_pond_info, by = "Plant.Code")
    
    #plant 6035 needs double pond acre
    if (year.i>=2015){
      df <- df %>% dplyr::mutate(pond_acres=ifelse(Plant.Code==6035,pond_acres*2,pond_acres))
    }
    
    #natural eval calculation
    #convert from acre-in/day to MG/day
    df<-df %>% dplyr::mutate(NatEV_Jan = pond_acres*EV_Jan*6272640*0.004329/1000000,
                             NatEV_Feb = pond_acres*EV_Feb*6272640*0.004329/1000000,
                             NatEV_Mar = pond_acres*EV_Mar*6272640*0.004329/1000000,
                             NatEV_Apr = pond_acres*EV_Apr*6272640*0.004329/1000000,
                             NatEV_May = pond_acres*EV_May*6272640*0.004329/1000000,
                             NatEV_Jun = pond_acres*EV_Jun*6272640*0.004329/1000000,
                             NatEV_Jul = pond_acres*EV_Jul*6272640*0.004329/1000000,
                             NatEV_Aug = pond_acres*EV_Aug*6272640*0.004329/1000000,
                             NatEV_Sep = pond_acres*EV_Sep*6272640*0.004329/1000000,
                             NatEV_Oct = pond_acres*EV_Oct*6272640*0.004329/1000000,
                             NatEV_Nov = pond_acres*EV_Nov*6272640*0.004329/1000000,
                             NatEV_Dec = pond_acres*EV_Dec*6272640*0.004329/1000000)
    
    #find multiple rows
    dfMulti <-
      df %>% dplyr::group_by(Plant.Code, cooling) %>% dplyr::summarise(countRows = length(percentAllocation),
                                                                       .groups = "keep")
    dfMulti <- dfMulti %>% dplyr::filter(countRows > 1)
    dfsingle <- dplyr::anti_join(df, dfMulti, by = c("Plant.Code", "cooling"))
    dfMulti <- dplyr::inner_join(df, dfMulti,  by = c("Plant.Code", "cooling"))
    
    #create dataframes for each row
    for (f in 1:max(dfMulti$countRows)) {
      eval(parse(text = paste0("cd_", t, ".", f, "<-dfMulti[0,]")))
    }
    
    #loop through plants
    for (p in unique(dfMulti$Plant.Code)) {
      dfsub <- dfMulti %>% dplyr::filter(Plant.Code == p) %>% dplyr::select(-countRows)
      #loop through cooling
      for (c in unique(dfsub$cooling)) {
        dfsubC <- dfsub %>% dplyr::filter(cooling == c)
        #loop through max rows
        for (r in 1:max(dfMulti$countRows)) {
          dfsubR <- dfsubC[r, ]
          if (nrow(dfsubR) != 0) {
            #bind to type specific object name
            eval(parse(
              text = paste0("cd_", t, ".", r, "<-rbind(cd_", t, ".", r, ",dfsubR)")
            ))
          }#if nrow!=0
        }#for r
      }#for c
    }#for p
    
    #loop thorugh max rows
    for (f in 2:(max(dfMulti$countRows) + 1)) {
      eval(parse(text = paste0("dfout<-cd_", t, ".", f - 1)))
      
      #subset and order columns
      dfout <- writeCSVheader(fewsr_prep(dfout), type = t)
      dfname <- paste0(years[i],
                       "_FEWS_",
                       fileNames[which(types == t)],
                       "_plants_input_",
                       toupper(letters[f]))
      
      FEWS_inputs[[(length(FEWS_inputs) + 1)]] <- dfout
      names(FEWS_inputs)[length(FEWS_inputs)] <- dfname
    }#each file
    
    #for plants with single rows
    dfout <- dfsingle
    dfout <- writeCSVheader(fewsr_prep(dfout), type = t)
    dfname <- paste0(years[i], "_FEWS_", fileNames[which(types == t)], "_plants_input_A")
    FEWS_inputs[[(length(FEWS_inputs) + 1)]] <- dfout
    names(FEWS_inputs)[length(FEWS_inputs)] <- dfname
    
  }#for type (pond,lake,river)
  
}

# rm(fewsr_inputs)
