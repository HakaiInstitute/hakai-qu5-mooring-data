# QU5 mooring data
Data from the temperature string mooring deployed near QU5 in Hayacinthe Bay, Quadra Island, BC from 2018-2022, and a portion of 2024
Also includes dissolved oxygen and conductivity from 2021-2022 and a portion of summer 2024.

Hakai Catalogue: https://catalogue.hakai.org/dataset/ca-cioos_7ddae37a-e706-45d2-8060-8306300a98c8
## References
- [Processed median daily temperatures / since October, 2018](https://hecate.hakai.org/sn/p/viewsndata.pl?dataTable=1daySamples&measurements=QU5_Mooring.WaterTemp_0_3m_Med,QU5_Mooring.WaterTemp_2m_Med,QU5_Mooring.WaterTemp_5m_Med,QU5_Mooring.WaterTemp_7_5m_Med,QU5_Mooring.WaterTemp_10m_Med,QU5_Mooring.WaterTemp_15m_Med,QU5_Mooring.WaterTemp_20m_Med,QU5_Mooring.WaterTemp_25m_Med,QU5_Mooring.WaterTemp_30m_Med,QU5_Mooring.WaterTemp_40m_Med,QU5_Mooring.WaterTemp_50m_Med,QU5_Mooring.WaterTemp_60m_Med)
- [Processed median daily temperatures / last year](https://hecate.hakai.org/sn/p/viewsndata.pl?dataTable=1daySamples&measurements=QU5_Mooring.WaterTemp_0_3m_Med,QU5_Mooring.WaterTemp_2m_Med,QU5_Mooring.WaterTemp_5m_Med,QU5_Mooring.WaterTemp_7_5m_Med,QU5_Mooring.WaterTemp_10m_Med,QU5_Mooring.WaterTemp_15m_Med,QU5_Mooring.WaterTemp_20m_Med,QU5_Mooring.WaterTemp_25m_Med,QU5_Mooring.WaterTemp_30m_Med,QU5_Mooring.WaterTemp_40m_Med,QU5_Mooring.WaterTemp_50m_Med,QU5_Mooring.WaterTemp_60m_Med&dateRange=last52weeks)
- [Processed median hourly temperatures / last year](https://hecate.hakai.org/sn/p/viewsndata.pl?dataTable=1hourSamples&measurements=QU5_Mooring.WaterTemp_0_3m_Med,QU5_Mooring.WaterTemp_2m_Med,QU5_Mooring.WaterTemp_5m_Med,QU5_Mooring.WaterTemp_7_5m_Med,QU5_Mooring.WaterTemp_10m_Med,QU5_Mooring.WaterTemp_15m_Med,QU5_Mooring.WaterTemp_20m_Med,QU5_Mooring.WaterTemp_25m_Med,QU5_Mooring.WaterTemp_30m_Med,QU5_Mooring.WaterTemp_40m_Med,QU5_Mooring.WaterTemp_50m_Med,QU5_Mooring.WaterTemp_60m_Med&dateRange=last52weeks)
- [Raw median hourly temperatures / last year](https://hecate.hakai.org/sn/p/viewsndata.pl?dataTable=1hourSamples&measurements=QU5_Mooring.WaterTemp_0_3m_Med,QU5_Mooring.WaterTemp_2m_Med,QU5_Mooring.WaterTemp_5m_Med,QU5_Mooring.WaterTemp_7_5m_Med,QU5_Mooring.WaterTemp_10m_Med,QU5_Mooring.WaterTemp_15m_Med,QU5_Mooring.WaterTemp_20m_Med,QU5_Mooring.WaterTemp_25m_Med,QU5_Mooring.WaterTemp_30m_Med,QU5_Mooring.WaterTemp_40m_Med,QU5_Mooring.WaterTemp_50m_Med,QU5_Mooring.WaterTemp_60m_Med&dateRange=last52weeks&original)
- [Google Drive folder](https://drive.google.com/drive/u/3/folders/1Z-PPje-oYIB89S4DL0S8tIQRyInKiTSu)
## Data flow
Roughly speaking, here are the steps required to retrieve data and get it online
- Download new measurements from the sensors
- Using the sensor related software, export the measurements to a CSV file
- Commit both the raw (hobo) and exported (csv) file to the repository.  There are separate folders for raw and processed data, although you can store them both in the same folders if that works better
- All new measurements recorded in the last few weeks should be visible online within a couple of hours.  If you think something may not be working correctly, contact Ray
- All new measurements recorded in the last year should be visible by the next day.  If you think something may not be working correctly, contact Ray
- All new measurements should be visible in the next few days.  This really only applies if you are adding measurements recorded more than a year ago, so should not happen very often, if ever

## Hakai Data Repository Tests
A series of tests are run automtically anytime changes are made to the repository main branch. If the test suceeded, all the latest changes will get merge to the production branch.
