#This software is preliminary or provisional and is subject to revision. It is being provided to meet
#the need for timely best science. The software has not received final approval by the U.S. Geological
#Survey (USGS). No warranty, expressed or implied, is made by the USGS or the U.S. Government as to the
#functionality of the software and related material nor shall the fact of release constitute any such
#warranty. The software is provided on the condition that neither the USGS nor the U.S. Government shall
#be held liable for any damages resulting from the authorized or unauthorized use of the software.

##################################################
## Script purpose:  This script is meant to streamline the workflow of running the 
##                  FEWSR and Tower models by providing a single file that sources scripts
##                    in the correct order
## Date: 02/16/2023
## Author: See data release authors (https://doi.org/10.5066/P9ZE2FVM)
## RequiredLibraries : svDialogs, dplyr, assertthat, data.table, fastmatch, stringi, stringr,
##                      tidyr, purrr, remotes, importThermoEIA, EIAplantAssociation, condenserDuty
##################################################



# setup -----

optloadinstall <- function(x) {
  if(x %in% utils::installed.packages()) {
    library(x, character.only = TRUE)
  } else {
    install.packages(x)
    library(x, character.only = TRUE)
  }
}

packages <-  c(
  "svDialogs", "dplyr", "assertthat", "data.table", "fastmatch", "stringi",
  "stringr", "tidyr", "purrr", "remotes"
)
lapply(X = packages, FUN = optloadinstall)


# identify filepaths -----


wd <- gsub(
  "3_run_model/wrapper_models.R|5_internal_aggregations/Wrapper_Internal.R", 
  "", 
  rstudioapi::getSourceEditorContext()$path
)

dependencies <- dirname(
  dirname(
    svDialogs::dlg_open(
      title = "Please select the monthlyCondenserDuty_2008-2020.csv file from the condenser duty data release (Gorman Sanisaca et al XXXX):"
    )$res
  )
)

# exports <- as.logical(svDialogs::dlg_input(message = "Save intermediates as .csv and .RDa? (TRUE or FALSE)", default = FALSE)$res)
exports <- FALSE
if(exports) {
  exportPath <- svDialogs::dlg_dir(
    title = "Select Location to Save Intermediary Files"
  )$res
}


if(!("3_run_model" %in% list.dirs(path = wd, full.names = FALSE))) {
  stop(
    paste0(
      "Selection of Galanter et al data release download has an unexpected ",
      "structure. Please retry selection, and ensure that file names and directory structures",
      "remain unchanged from download."
    )
  )
}
if(!("Published_Results" %in% list.dirs(path = dependencies, full.names = FALSE))) {
  stop(
    paste0(
      "Selection of Gorman Sanisaca et al data release download has an ",
      "unexpected structure. Please retry selection, and ensure that file names and directory structures",
      "remain unchanged from download."
      
    )
  )
}

# Load libraries -----

if("importThermoEIA" %in% utils::installed.packages()) {
  library(importThermoEIA)
} else{
  remotes::install_local(
    file.path(dependencies, "Rpackages", "importThermoEIA_1.0.tar.gz"),
    upgrade = "never"
  )
  library(importThermoEIA)
}
if("EIAplantAssociation" %in% utils::installed.packages()) {
  library(EIAplantAssociation)
} else{
  remotes::install_local(
    file.path(dependencies, "Rpackages", "EIAplantAssociation_1.0.tar.gz"),
    upgrade="never"
  )
  library(EIAplantAssociation)
}

# Given current rate of updates, just reinstall this each time
remotes::install_local(
  file.path(dependencies, "Rpackages", "condenserDuty_1.0.tar.gz"), upgrade="never"
)



# Source scripts
print("Running formatENV.R")
source(file.path(wd, "3_run_model", "formatENV.R"), local = TRUE)
if(exports) {
  save(fewsr_inputs, file = file.path(exportPath, "fewsr_inputs.RDa"))
  walk2(
    fewsr_inputs, 
    names(fewsr_inputs), 
    ~write.csv(.x, file.path(exportPath, paste0(.y, "_fewsr_inputs.csv")))
  )
  save(tower_inputs, file = file.path(exportPath, "tower_inputs.RDa"))
  walk2(
    tower_inputs, 
    names(tower_inputs), 
    ~write.csv(.x, file.path(exportPath, paste0(.y, "_tower_inputs.csv")))
  )
}
print("Running Prep_FEWSR_loop.R")
source(file.path(wd, "3_run_model", "Prep_FEWSR_loop.R"))
if(exports) {
  save(FEWS_inputs, file = file.path(exportPath, "FEWS_inputs.RDa"))
  walk2(
    FEWS_inputs, 
    names(FEWS_inputs), 
    ~write.csv(.x, file.path(exportPath, paste0(.y, ".csv")))
  )
}
print("Running Prep_Tower_loop.R")
source(file.path(wd, "3_run_model", "Prep_Tower_loop.R"))
if(exports) {
  save(tower_input, file = file.path(exportPath, "tower_input.RDa"))
  walk2(
    tower_input, 
    names(tower_input),
    ~write.csv(.x, file.path(exportPath, paste0(.y, ".csv")))
  )
}
print("Running fewsr.R")
source(file.path(wd, "3_run_model", "fewsr.R"), local = TRUE)
print("Running run_fewsr_mult_years.R")
source(file.path(wd, "3_run_model", "run_fewsr_mult_years.R"))
if(exports) {
  save(fewsr_output, file = file.path(exportPath, "fewsr_output.RDa"))
  walk2(
    fewsr_output,
    names(fewsr_output),
    ~write.csv(.x, file.path(exportPath, paste0(.y, ".csv")))
  )
}
print("Running Tower_model.R")
source(file.path(wd, "3_run_model", "Tower_model.R"))
if(exports) {
  save(tower_output, file = file.path(exportPath, "tower_output.RDa"))
  walk2(
    tower_output,
    names(tower_output),
    ~write.csv(.x, file.path(exportPath, paste0(.y, ".csv")))
  )
}
print("Running compileFEWSRtowerForRelease.R")
source(file.path(wd, "3_run_model", "compileFEWSRtowerForRelease.R"))
if(exports) {
  save(monthData, file = file.path(exportPath, "monthData.RDa"))
  write.csv(monthData, file.path(exportPath, "monthData.csv"))
  save(annualData, file = file.path(exportPath, "annualData.RDa"))
  write.csv(annualData, file.path(exportPath, "annualData.csv"))
}
