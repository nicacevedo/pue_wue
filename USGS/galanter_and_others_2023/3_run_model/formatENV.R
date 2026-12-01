#This software is preliminary or provisional and is subject to revision. It is being provided to meet
#the need for timely best science. The software has not received final approval by the U.S. Geological
#Survey (USGS). No warranty, expressed or implied, is made by the USGS or the U.S. Government as to the
#functionality of the software and related material nor shall the fact of release constitute any such
#warranty. The software is provided on the condition that neither the USGS nor the U.S. Government shall
#be held liable for any damages resulting from the authorized or unauthorized use of the software.

##################################################
## Script purpose: Format environmental data and condenser duty results for analysis in Tower and FEWSR
## Date: 02/16/2023
## Author: See data release authors (https://doi.org/10.5066/P9ZE2FVM)
## RequiredLibraries : dplyr
##################################################

#load required libraries
# install.packages("dplyr")

## Setup ----

library(dplyr)

years <- seq(2008, 2020, 1)

missingWT <-
  read.csv(file.path(wd, "1_model_inputs", "missingWTdata.csv"))
cd_env_allyears <- read.csv(
  file.path(wd, "2_intermediate_data", "cd_env_2008-2020.csv")
)

missingEIA_id <- data.frame(Plant.Code = numeric(0), YEAR = numeric(0))

fewsr_inputs <- list()
tower_inputs <- list()

cd_env_allyears_wide <- cd_env_allyears %>%
  mutate(month = base::month.abb[month]) %>%
  rename_with(.cols = everything(), ~gsub("_C|_MMBtu|_in|_mph", "", .)) %>%
  pivot_wider(
    id_cols = c(
      "Plant.Code", "cooling", "percentAllocation", "YEAR", "t_source",
      "water_source", "gsf_v11_id", "prms_id"
    ),
    names_from = "month",
    values_from = c("CD", "WT", "DB", "WB", "WS", "EV"),
    values_fn = list
  )  %>%
  unnest_longer(col = contains(month.abb))

## Loop through years ----

for (i in 1:length(years)) {
  y <- years[i]
  print(y)

  df <- cd_env_allyears_wide %>% filter(YEAR == y)
  # get rid of WT_month_x columns ----
  df <- df %>% dplyr::select(-(starts_with("WT_") &
                                 ends_with("_x")))
  names(df)[regexpr("WT_", names(df)) > 0] <- gsub(
    "_y", "", names(df)[regexpr("WT_", names(df)) > 0]
  )

  #clean up instances of multiple CDs ----
  testCount <-
    df %>% dplyr::select(
      Plant.Code, cooling, percentAllocation, starts_with("CD_")
    )
  testCount <- testCount[!duplicated(testCount), ]
  testCount <- testCount %>%
    dplyr::select(
      Plant.Code, cooling, percentAllocation, starts_with("CD_")
    ) %>%
    dplyr::group_by(Plant.Code, cooling, percentAllocation) %>%
    dplyr::summarise(countJan = length(CD_Jan), .groups = "keep")
  badCount <- testCount %>% dplyr::filter(countJan > 1)

  #clean up instances of multiple t_source ----
  testCount2 <-
    df %>% dplyr::group_by(Plant.Code, cooling, percentAllocation) %>%
    dplyr::summarise(countT = length(unique(t_source)), .groups = "keep")
  badCount2 <- testCount2 %>% dplyr::filter(countT > 1)

  dfDups <-
    dplyr::inner_join(
      df,
      badCount2 %>% dplyr::select(Plant.Code, cooling, percentAllocation),
      by = c("Plant.Code", "cooling", "percentAllocation")
    )

  dfNOdup <-
    dplyr::anti_join(df,
                     badCount2,
                     by = c("Plant.Code", "cooling", "percentAllocation"))

  dfDups <- dfDups %>% dplyr::filter(t_source == "sntemp")

  df.out <- rbind(dfNOdup, dfDups)
  df.out <- df.out[order(df.out$Plant.Code), ]

  #check all dups removed ----
  testCount <- df.out %>%
    dplyr::select(Plant.Code, cooling, percentAllocation, starts_with("CD_"))
  testCount <- testCount[!duplicated(testCount), ]
  testCount <- testCount %>%
    dplyr::select(Plant.Code, cooling, percentAllocation, starts_with("CD_")) %>%
    dplyr::group_by(Plant.Code, cooling, percentAllocation) %>%
    dplyr::summarise(countJan = length(CD_Jan), .groups = "keep")
  badCount3 <- testCount %>% dplyr::filter(countJan > 1)

  subMissing <- missingWT %>% dplyr::filter(YEAR == y)
  subMissingGW <- subMissing %>% dplyr::filter(gw_municipal == 1)
  subMissingPond <- subMissing %>% dplyr::filter(pond == 1)

  #replace gw and municipal with annual average DB ----
  gwM <-
    df.out %>% dplyr::filter(
      water_source %in% c("gw", "gw_municipal", "municipal", "sw_municipal") |
        Plant.Code %in% subMissingGW$Plant.Code
    )
  df.out <-
    df.out %>% dplyr::filter(
      !water_source %in% c("gw", "gw_municipal", "municipal", "sw_municipal") &
        !Plant.Code %in% subMissingGW$Plant.Code
    )
  gwM <- gwM %>%
    dplyr::mutate(
      across(
        contains("WT"),
        ~rowSums(select(gwM, starts_with("DB_")), na.rm = T) / 12
      )
    )
  df.out <- bind_rows(df.out, gwM)

  # replace ponds with monthly average DB ----
  pond<-df.out %>% filter(cooling=="pond" | Plant.Code %in% subMissingPond$Plant.Code)
  df.out<-df.out %>% filter(cooling!="pond"  & !Plant.Code %in% subMissingPond$Plant.Code)
  pond<-pond %>% dplyr::mutate(WT_Jan = DB_Jan,
                               WT_Feb = DB_Feb,
                               WT_Mar = DB_Mar,
                               WT_Apr = DB_Apr,
                               WT_May = DB_May,
                               WT_Jun = DB_Jun,
                               WT_Jul = DB_Jul,
                               WT_Aug = DB_Aug,
                               WT_Sep = DB_Sep,
                               WT_Oct = DB_Oct,
                               WT_Nov = DB_Nov,
                               WT_Dec = DB_Dec)
  df.out<-bind_rows(df.out,pond)


  #change -99.9, -98.9, and -999 codes to monthly average dry bulb ----
  #also if water temperature is NA but t_source is not (indicating value was missing in the source)
  df.out<-df.out %>%
    rowwise() %>%
    dplyr::mutate(
      WT_Jan = ifelse(WT_Jan %in% c(-99.9, -98.9, -999) | (!is.na(t_source) & is.na(WT_Jan)),
                      DB_Jan,WT_Jan),
      WT_Feb = ifelse(WT_Feb %in% c(-99.9, -98.9, -999) | (!is.na(t_source) & is.na(WT_Feb)),
                      DB_Feb,WT_Feb),
      WT_Mar = ifelse(WT_Mar %in% c(-99.9, -98.9, -999)| (!is.na(t_source) & is.na(WT_Mar)),
                      DB_Mar,WT_Mar),
      WT_Apr = ifelse(WT_Apr %in% c(-99.9, -98.9, -999) | (!is.na(t_source) & is.na(WT_Apr)),
                      DB_Apr,WT_Apr),
      WT_May = ifelse(WT_May %in% c(-99.9, -98.9, -999)| (!is.na(t_source) & is.na(WT_May)),
                      DB_May,WT_May),
      WT_Jun = ifelse(WT_Jun %in% c(-99.9, -98.9, -999)| (!is.na(t_source) & is.na(WT_Jun)),
                      DB_Jun,WT_Jun),
      WT_Jul = ifelse(WT_Jul %in% c(-99.9, -98.9, -999)|(!is.na(t_source) & is.na(WT_Jul)),
                      DB_Jul,WT_Jul),
      WT_Aug = ifelse(WT_Aug %in% c(-99.9, -98.9, -999) |(!is.na(t_source) & is.na(WT_Aug)),
                      DB_Aug,WT_Aug),
      WT_Sep = ifelse(WT_Sep %in% c(-99.9, -98.9, -999) |(!is.na(t_source) & is.na(WT_Sep)),
                      DB_Sep,WT_Sep),
      WT_Oct = ifelse(WT_Oct %in% c(-99.9, -98.9, -999) |(!is.na(t_source) & is.na(WT_Oct)),
                      DB_Oct,WT_Oct),
      WT_Nov = ifelse(WT_Nov %in% c(-99.9, -98.9, -999) |(!is.na(t_source) & is.na(WT_Nov)),
                      DB_Nov,WT_Nov),
      WT_Dec = ifelse(WT_Dec %in% c(-99.9, -98.9, -999) |(!is.na(t_source) & is.na(WT_Dec)),
                      DB_Dec,WT_Dec)
    )

  # Replace any negative WT values with 0 ----

  df.out<-df.out %>%
    rowwise() %>%
      mutate(
        WT_Jan = ifelse(WT_Jan < 0, 0, WT_Jan),
        WT_Feb = ifelse(WT_Feb < 0, 0, WT_Feb),
        WT_Mar = ifelse(WT_Mar < 0, 0, WT_Mar),
        WT_Apr = ifelse(WT_Apr < 0, 0, WT_Apr),
        WT_May = ifelse(WT_May < 0, 0, WT_May),
        WT_Jun = ifelse(WT_Jun < 0, 0, WT_Jun),
        WT_Jul = ifelse(WT_Jul < 0, 0, WT_Jul),
        WT_Aug = ifelse(WT_Aug < 0, 0, WT_Aug),
        WT_Sep = ifelse(WT_Sep < 0, 0, WT_Sep),
        WT_Oct = ifelse(WT_Oct < 0, 0, WT_Oct),
        WT_Nov = ifelse(WT_Nov < 0, 0, WT_Nov),
        WT_Dec = ifelse(WT_Dec < 0, 0, WT_Dec)
      )




  df.out <- df.out[order(df.out$Plant.Code), ]


  if (any(is.na(df.out$eia_id))) {
    missing <- df.out %>% dplyr::filter(is.na(eia_id))
    missing <- missing %>% dplyr::select(Plant.Code)
    missing$YEAR <- rep(y, nrow(missing))
    missing <- missing[!duplicated(missing), ]
    missingEIA_id <- rbind(missingEIA_id, missing)
  }

  df.out<-df.out %>% select(all_of(names(df)[regexpr("EV_",names(df))<0]),starts_with("EV_"))
  df.out.winter<-df.out %>% select(-starts_with("EV_"))

  #create winterized file for tower by replacing DB & WB < 4.44 with 4.44 ----
  df.out.winter <-
    df.out %>% dplyr::mutate(
      DB_Jan = ifelse(DB_Jan < 4.44, 4.44, DB_Jan),
      DB_Feb = ifelse(DB_Feb < 4.44, 4.44, DB_Feb),
      DB_Mar = ifelse(DB_Mar < 4.44, 4.44, DB_Mar),
      DB_Apr = ifelse(DB_Apr < 4.44, 4.44, DB_Apr),
      DB_May = ifelse(DB_May < 4.44, 4.44, DB_May),
      DB_Jun = ifelse(DB_Jun < 4.44, 4.44, DB_Jun),
      DB_Jul = ifelse(DB_Jul < 4.44, 4.44, DB_Jul),
      DB_Aug = ifelse(DB_Aug < 4.44, 4.44, DB_Aug),
      DB_Sep = ifelse(DB_Sep < 4.44, 4.44, DB_Sep),
      DB_Oct = ifelse(DB_Oct < 4.44, 4.44, DB_Oct),
      DB_Nov = ifelse(DB_Nov < 4.44, 4.44, DB_Nov),
      DB_Dec = ifelse(DB_Dec < 4.44, 4.44, DB_Dec),
      WB_Jan = ifelse(WB_Jan < 4.44, 4.44, WB_Jan),
      WB_Feb = ifelse(WB_Feb < 4.44, 4.44, WB_Feb),
      WB_Mar = ifelse(WB_Mar < 4.44, 4.44, WB_Mar),
      WB_Apr = ifelse(WB_Apr < 4.44, 4.44, WB_Apr),
      WB_May = ifelse(WB_May < 4.44, 4.44, WB_May),
      WB_Jun = ifelse(WB_Jun < 4.44, 4.44, WB_Jun),
      WB_Jul = ifelse(WB_Jul < 4.44, 4.44, WB_Jul),
      WB_Aug = ifelse(WB_Aug < 4.44, 4.44, WB_Aug),
      WB_Sep = ifelse(WB_Sep < 4.44, 4.44, WB_Sep),
      WB_Oct = ifelse(WB_Oct < 4.44, 4.44, WB_Oct),
      WB_Nov = ifelse(WB_Nov < 4.44, 4.44, WB_Nov),
      WB_Dec = ifelse(WB_Dec < 4.44, 4.44, WB_Dec)
    )


  # Check for WT > 40 degrees ----
  # dfHighWT <- df.out
  #
  # dfHighWT <- dfHighWT %>% dplyr::filter(
  #   WT_Jan > 40 |
  #     WT_Feb > 40 |
  #     WT_Mar > 40 |
  #     WT_Apr > 40 |
  #     WT_May > 40 |
  #     WT_Jun > 40 |
  #     WT_Jul > 40 |
  #     WT_Aug > 40 |
  #     WT_Sep > 40 |
  #     WT_Oct > 40 |
  #     WT_Nov > 40 |
  #     WT_Dec > 40
  # )
  # if (nrow(dfHighWT) != 0) {
  #   dfHighWT$YEAR <- rep(y, nrow(dfHighWT))
  #   if (!exists("dfHighWT_all")) {
  #     dfHighWT_all <- dfHighWT
  #   } else{
  #     dfHighWT_all <- rbind(dfHighWT_all, dfHighWT)
  #   }
  # }

  # Save output ----
  if (identical(badCount, badCount3)) {
    fewsr_inputs[[i]] <- df.out %>% dplyr::ungroup()
    names(fewsr_inputs)[i] <- y
    tower_inputs[[i]] <- df.out.winter %>% dplyr::ungroup()
    names(tower_inputs)[i] <- y
  } else{
    extraDups <- dplyr::anti_join(badCount3, badCount)
    extraDups$YEAR <- rep(y, nrow(extraDups))
    if (!exists("extraDupsALL")) {
      extraDupsALL <- extraDups
    } else{
      extraDupsALL <- rbind(extraDupsALL, extraDups)
    }
  }
}
