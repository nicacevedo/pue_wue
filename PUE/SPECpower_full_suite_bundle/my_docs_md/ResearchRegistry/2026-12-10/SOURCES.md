# Literature and data register

The December reviews used two supplied collections (DC Modeling.zip and Archive.zip), the original project proposal, and existing repository sources. These are acquisition/provenance links and intended roles; no claim all raw files or supplements are in Git. Check redistribution licenses. Retain one principal paper version, identify duplicates by hash, pin external code releases. Recheck exact citation metadata before publication.

| Source | Link | Role |
|---|---|---|
| SPECpower_ssj2008 | https://www.spec.org/power_ssj2008/ | CPU server power |
| Enskat/Wiesner GPU benchmark | https://arxiv.org/abs/2608.03880 ; https://github.com/dos-group/gpu_power_benchmark | GPU MFU/activity, normalization and holdout |
| H100/B200 training data | https://doi.org/10.1038/s41597-026-07496-6 ; https://doi.org/10.6084/m9.figshare.31654879 | independent GPU telemetry |
| Vercellino et al. | https://arxiv.org/abs/2604.07345 ; https://data.nlr.gov/submissions/312 | training/inference workload profiles |
| Philly traces / Jeon | https://github.com/msr-fiddle/philly-traces ; https://www.usenix.org/conference/atc19/presentation/jeon | gang scheduling/job traces |
| Tiresias | https://www.usenix.org/conference/nsdi19/presentation/gu | preemption and scheduling |
| Gandiva | https://www.usenix.org/conference/osdi18/presentation/xiao | time sharing/migration |
| Gavel | https://www.usenix.org/conference/osdi20/presentation/narayanan-deepak | heterogeneous throughput |
| Pollux | https://www.pdl.cmu.edu/PDL-FTP/CloudComputing/osdi21-pollux_abs.shtml | goodput, elastic batch |
| Sia | https://pdl.cmu.edu/ftp/BigLearning/sia_sosp23-final_abs.shtml | elastic heterogeneous training |
| MLPerf inference | https://mlcommons.org/benchmarks/inference-datacenter/ | inference power/performance |
| Frontier | https://doi.org/10.1038/s41597-024-03913-w ; https://doi.org/10.6084/m9.figshare.24391240.v4 | fluid transport / facility measurements |
| Summit | https://github.com/at-aaims/summit_power_and_thermal_data | alternate thermal/power data |
| RP-1043 Comstock/Braun | https://www.sandia.gov/raiice/2026/09/29/chiller-operation-data-set/ | raw chiller healthy/fault runs; original report needed |
| Gordon et al. 2000 | https://doi.org/10.1016/S1359-4311(99)00082-4 | condenser-flow dependence |
| Kim & Kim | https://doi.org/10.3390/su17052196 | in-situ COP calibration |
| Chiller adaptation | https://doi.org/10.3390/buildings16030673 | domain transfer, RP1043 |
| EnergyPlus native libraries | https://github.com/NatLabRockies/EnergyPlus/tree/v25.1.0/datasets | Chillers.idf, AirCooledChiller.idf; native domains |
| ASHRAE Handbook | https://handbook.ashrae.org/ | thermal/equipment/psychrometric reference |
| Qureshi–Zubair | https://doi.org/10.1080/01457630600846372 | simple evaporation correlation |
| An et al. | https://doi.org/10.1016/j.energy.2026.143205 | heat-to-water latent fraction, daily calibration |
| Kloppers & Kroeger | https://doi.org/10.1016/j.ijheatmasstransfer.2004.09.004 | Merkel/Poppe formulation |
| Navarro | https://doi.org/10.1016/j.applthermaleng.2024.123718 | flow-dependent transfer correlations |
| Serrano 2024 | https://doi.org/10.1016/j.energy.2024.131844 | physical/ANN evaporation comparison |
| Gheni et al. | https://doi.org/10.1016/j.enconman.2025.120349 | gray-box tower thermal models |
| Almeria | https://zenodo.org/records/10806201 | measured tower campaigns |
| SOLhycool | https://github.com/juan11iguel/SOLhycool ; https://doi.org/10.1016/j.enconman.2025.120752 ; https://zenodo.org/records/18756029 | coupled wet/dry measurements, code/thesis |
| Fan et al. | https://doi.org/10.1016/j.apenergy.2021.117337 | Modelica free/partial/mechanical cooling |
| Grahovac et al. | https://doi.org/10.1080/23744731.2023.2276011 ; https://github.com/lbl-srg/obc/tree/6458d9a621/examples/case_study_2 | plant controls |
| NREL thermosyphon | https://docs.nlr.gov/docs/fy18osti/72196.pdf | field hybrid warm-water cooling |
| FlexCoolDC | https://doi.org/10.1145/3632775.3661936 | integrated water-energy optimization |
| Karimi | https://doi.org/10.1016/j.applthermaleng.2025.126802 | cooling architecture/climate comparison |
| Sanchez | https://github.com/SAAAHco/MTX_Climate_Datacenters ; https://www.sciencedirect.com/science/article/pii/S2772427126002603 | thermodynamic sensitivity |
| Lei/Masanet | https://doi.org/10.1016/j.resconrec.2022.106323 ; https://doi.org/10.1016/j.resconrec.2025.108310 | facility PUE/WUE and workload accounting |
| Masanet best practices | https://arxiv.org/abs/2610.04735 | boundary/uncertainty practices |
| DOE M&V | https://www.energy.gov/sites/default/files/2025-09/femp_mv_5_0_data-center-addendum_092025.pdf | measurement protocols |
| Islam WACE | https://www.usenix.org/conference/icac14/technical-sessions/presentation/islam | water-aware scheduling |
| Macknick | https://doi.org/10.1088/1748-9326/7/4/045802 | operational technology water factors |
| Meldrum | https://doi.org/10.1088/1748-9326/8/1/015031 | lifecycle factors |
| USGS reanalysis | https://doi.org/10.5066/P9ZE2FVM ; https://doi.org/10.1016/j.envsoft.2024.106265 | modeled thermoelectric water |
| EIA 923 | https://www.eia.gov/electricity/data/eia923/ | plant generation/cooling |
| Ren sustainability data | https://github.com/Ren-Research/Water-Sustainability-Dataset | granular water/energy comparison |
| DOE tower management | https://www.energy.gov/cmei/femp/best-management-practice-10-cooling-tower-management | COC and water balance |

Also retain Braun (1988 thesis/1989 cooling-tower model), Kloppers dissertation, Gordon–Ng 1995, original RP1043 report, original project Prineville meters. Missing priority inputs: real matched facility power/heat/water, GPU wall power and throughput, wet equipment maps at warm CHWS, original supplemental/raw data from An/Karimi, verified raw RP1043 metadata. Original review identified duplicates in both archives; deduplicate by SHA before redistribution.

## LB01 source pins

- Jiang et al., WaterSplit, IPDPS 2026: https://github.com/LukeJYK/IPDPS26_WaterSplit (504dd4b179de5f9f58345486487518ad56bc9480); https://doi.org/10.5281/zenodo.21711036. Original complete artifact not recovered; source equation replay and 48-hour excerpt only.
- Lei–Masanet code: https://github.com/nuoaleon/Data-Center-Water-footprint (2cc53bee89b0a61bdad10c02b4d170d7f673e2dc).
- Source archive identities: Archive.zip, 389652356 bytes, SHA-256 47dedc36c5b4546f98d8a2adb3e6e6dee8f93e8ff885812023aaf4b735ef7fe1; DC Modeling.zip, 174770933 bytes, SHA-256 bdc41ae15d9c00c87bdf1eb7a34828d7791745fd7cfc3fb139810aa57aa3b4fc. Local archival package and precise source pins in [LB01](LITERATURE_BENCHMARK_LB01.md).

## LB02

Qureshi–Zubair (2006), https://doi.org/10.1080/01457630600846372 (Eqs.8–10); An et al. (2026), https://doi.org/10.1016/j.energy.2026.143205 (Eqs.6–8, site-specific 0.85); Hu, Lee & Lee (2022), https://arxiv.org/abs/2209.03668; Mandi et al. (2025), https://papers.nips.cc/paper_files/paper/2025/hash/ef158a0d4f5364741a571b8d1d44fb1b-Abstract-Conference.html. Original equations checked from archived copies. SOLhycool and WaterSplit pins/notice and dependency versions in [archive](LB02_recoverability/ARCHIVE_NOTE.md).

## LB03 sources

Zhang, Li and Wang (2024) https://doi.org/10.1007/s12273-024-1167-9 Tables 4–5 (CC BY 4.0); RP1043 workbooks from project DC Modeling.zip; EnergyPlus v25.1.0 native IDFs; WaterSplit pinned 504dd4b179de5f9f58345486487518ad56bc9480, Zenodo 21711036 v2 (artifact unavailable); SOLhycool archived baaff50, native runtime unavailable. Exact hashes and limitations in [LB03](LB03_equipment_joint_repair/REPORT.md).
