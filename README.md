# QU5 mooring data
Data from the temperature string mooring deployed near QU5 in Hayacinthe Bay, Quadra Island, BC from 2018-2022, and a portion of 2024
Also includes dissolved oxygen and conductivity from 2021-2022 and a portion of summer 2024.

Hakai Catalogue: https://catalogue.hakai.org/dataset/ca-cioos_7ddae37a-e706-45d2-8060-8306300a98c8
## Data flow
Roughly speaking, here are the steps required to retrieve data and get it online
- Download new measurements from the sensors
- Using the sensor related software, export the measurements to a CSV file
- Commit both the raw (hobo) and exported (csv) file to the repository.  There are separate folders for raw and processed data, although you can store them both in the same folders if that works better
- All new measurements recorded in the last few weeks should be visible online within a couple of hours.  If you think something may not be working correctly, contact data@hakai.org
- All new measurements recorded in the last year should be visible by the next day.  If you think something may not be working correctly, contact data@hakai.org
- All new measurements should be visible in the next few days.  This really only applies if you are adding measurements recorded more than a year ago, so should not happen very often, if ever

## Hakai Data Repository Tests
A series of tests are run automtically anytime changes are made to the repository main branch. If the test suceeded, all the latest changes will get merge to the production branch.
