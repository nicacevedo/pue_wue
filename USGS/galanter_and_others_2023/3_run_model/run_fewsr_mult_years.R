#This software is preliminary or provisional and is subject to revision. It is being provided to meet
#the need for timely best science. The software has not received final approval by the U.S. Geological
#Survey (USGS). No warranty, expressed or implied, is made by the USGS or the U.S. Government as to the
#functionality of the software and related material nor shall the fact of release constitute any such
#warranty. The software is provided on the condition that neither the USGS nor the U.S. Government shall
#be held liable for any damages resulting from the authorized or unauthorized use of the software.

##################################################
## Script purpose:  Run the FEWS model for each plant/Year/cooling type combination
## Date: 02/16/2023
## Author: See data release authors (https://doi.org/10.5066/P9ZE2FVM)
## RequiredLibraries : assertthat, data.table, fastmatch, stringi, dplyr
##################################################

# Call the libraries

# install.packages("assertthat")
# install.packages("data.table")
# install.packages("fastmatch")
# install.packages("stringi")
# install.packages("dplyr")

library(assertthat)
library(data.table)
library(fastmatch)
library(stringi)
library(dplyr)

# Run fewsr2 function, line 121 of fewsr_v2.R

# list of the files within the directory
input_files <-FEWS_inputs
# dictionary to link part of the file with the type of model
model_d <- (c("Big_" = "lake", "Rive" = "river", "Pond" = "pond", "Sali" = "lake"))
# Loop through the files
# run the appropriate model (lake, river, pond, saline [lake])
# output the file as the same input file name but replace 'input' as 'output'

fewsr_output <- list()

for (i in 1:length(input_files)) {
  name  <- names(input_files)[i]
  model <- as.character(model_d[substr(name, 11,14)]) # get the 11th through 14th char of the file name to determine the model type
  # file <- paste0(input_path, name)
  
  if(i == 1) {year_o <- -9999} else {year_o <- year}
  
  year<-as.numeric(substr(name,1,4))
  if(i != 1) {if(year != year_o) {print(year)}} else {if(year_o == -9999) {print(year)}}
  
  #output file
  output_f <- sub('input', 'output', name)
  # output_f <- as.character(str_sub(output_f, 1, -5))
  fewsr_output[i] <- list(fewsr(file = input_files[[i]], type = model, year = year))
  names(fewsr_output)[i] <- output_f
}

# rm(FEWS_inputs)
# rm(fewsr2)