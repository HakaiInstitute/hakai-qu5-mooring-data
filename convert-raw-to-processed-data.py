import pandas as pd
import numpy as np
from process_ocean_data import read

import os
import re

import multiprocessing

from sqlalchemy import create_engine
from dotenv import dotenv_values

config = dotenv_values(".env")

engine = create_engine("sqlite:///" + os.getcwd() + "/test_database.db", echo=False)
stats = ["mean", "min", "max", "std", "median"]

groupby = [
    "station",
    "instrument_manufacturer",
    "instrument_model",
    "instrument_sn",
    "target_depth",
]

get_stats_from = [
    "corr_water_temp",
    "raw_water_temp",
    "corr_air_temp",
    "raw_air_temp",
    "raw_cond",
    "corr_cond",
    "raw_pressure",
    "corr_pressure",
    "salinity",
    "pressure",
    "raw_do_mg_l",
    "cor_do_mg_l",
]

ignored_variables = [
    "deployment_time",
    "comment",
    "temperature_correction",
    "conductivity_correction",
    "oxygen_correction",
    "instrument_manufacturer",
    "instrument_model",
    "instrument_sn",
]
stat_mapping_to_hakai = {"mean": "avg", "median": "med", "first": ""}


def read_instrument_log(path):
    # Read Instrument Log
    df_log = pd.read_csv(path)
    df_log["deployment_time"] = pd.to_datetime(df_log["deployment_time"], utc=True)
    df_log["deployment_id"] = (
        df_log["instrument_model"]
        + "_"
        + df_log["instrument_sn"]
        + "_"
        + df_log["deployment_time"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    return df_log


def rename_variables(columns):
    """
    Rename variables by following the hakai table convention "{site}_{depth}_{stat/flag_type}
    """
    new_column = []
    for column in columns:
        if type(column) is str:
            new_column.append(column)
            continue

        # Tuple types
        name, stat = column[0:2]
        # Map start term to hakai equivalent
        stat = stat_mapping_to_hakai.get(stat, stat)

        # Depth
        depth = None
        if len(column) == 3:
            if column[2] < 0 and not re.search("air", name):
                # Replace depth by Air if not already in the name
                depth = "Air"
            else:
                depth = re.sub("_0+", "", f"{column[2]}m".replace(".", "_")(".0*"))

        # Group name components
        new_column.append(
            f"{name}{'_'+ depth + '_' if depth else ''}{'_' + stat if stat else ''}"
        )
    return new_column


def process_instrument_data(path):

    # Process
    print(f"Process {path}")
    file_extension = path.rsplit(".")[1]

    if file_extension == "csv":
        instrument_type = "tidbit"
        df, metadata = read.onset.tidbit_csv(path)
        df = df.drop(
            columns=[
                "coupler_detached",
                "coupler_attached",
                "stopped",
                "end_of_file",
            ]
        ).rename(columns={"temperature": "raw_temp"})
    elif file_extension == "MON":
        instrument_type = "ctddivers"
        df, metadata = read.van_essen_instruments.MON(path)
        df["instrument_manufacturer"] = "Van Essen"
        df["instrument_model"] = "CTD-Divers"
        df["instrument_sn"] = re.search("X\d+", metadata["instrument_sn"])[0]
        df = df.rename(
            columns={
                "PRESSURE": "raw_pressure",
                "TEMPERATURE": "raw_water_temp",
                "CONDUCTIVITY": "raw_cond",
            }
        ).drop(columns=["SPEC.COND."], errors="ignore")

    elif file_extension == "txt":
        if path.endswith("Cat.TXT"):
            print("Ignore Cat.TXT files")
            return
        instrument_type = "minidot"
        df, metadata = read.pme.minidot_txt(path)

        df["instrument_manufacturer"] = metadata["instrument_manufacturer"]
        df["instrument_model"] = metadata["instrument_model"]
        df["instrument_sn"] = metadata["instrument_sn"]
        df = df.rename(
            columns={
                "BV (Volts)": "battery_voltage",
                "T (deg C)": "raw_water_temp",
                "DO (mg/l)": "raw_do_mg_l",
                "Q ()": "q",
            }
        ).drop(columns="Time (sec)")
    else:
        print(f"Ignore {path}")
        return

    # Match data to instrument_log matching entry for this instrument prior to the record date
    df_merged = pd.merge_asof(
        df,
        df_log,
        by=["instrument_manufacturer", "instrument_model", "instrument_sn"],
        right_on="deployment_time",
        left_on="time",
    )

    # Split air vs water data if tidbit data
    if "raw_temp" in df_merged and instrument_type == "tidbit":
        df_merged["raw_air_temp"] = df_merged.loc[
            df_merged["target_depth"] < 0, "raw_temp"
        ]
        df_merged["raw_water_temp"] = df_merged.loc[
            df_merged["target_depth"] >= 0, "raw_temp"
        ]
        df_merged.drop(columns=["raw_temp"])

    # Apply Calibration Corrections from log
    if "raw_temp" in df_merged:
        print("Apply temperature correction")
    if "raw_cond" in df_merged:
        print("Apply conductivity correction")
    if "raw_do" in df_merged:
        print("Apply dissolved oxygen correction")

    # Drop columns to be ignored by the database
    df_merged = df_merged.drop(columns=ignored_variables)

    # TODO Run QARTOD Tests
    # TODO Map Hakai SN Flag Convention

    # Let's place some placeholder for now
    for variable in get_stats_from:
        if variable in df_merged:
            df_merged[variable + "_ql"] = None
            df_merged[variable + "_qc"] = None
            df_merged[variable + "_uql"] = None

    # Generate 5min and hourly data aggregation method
    aggregate_methods = {}
    for var in df_merged:
        if var in get_stats_from:
            aggregate_methods[var] = stats
        elif var not in ["time", "station"]:
            aggregate_methods[var] = "first"

    for deployment, df_group in df_merged.groupby(["station", "deployment_id"]):

        # Split deployment group
        station, deployment_id = deployment

        # Database Tables are station specific so let's drop the station column
        df_group = df_group.drop(columns=["station"])

        # Resample data 5min (with interpolation and fill in) and hourly
        df_5min = (
            df_group.resample("5min", on="time")
            .agg(aggregate_methods)
            .interpolate(method="linear", limit=3)
            .fillna(method="ffill", limit=3)
        )
        df_1h = df_group.resample("1h", on="time").agg(aggregate_methods)

        # Rename variable names to match hakai sn
        df_5min.columns = rename_variables(df_5min.columns)
        df_1h.columns = rename_variables(df_1h.columns)

        # Upload data to temporary database tables
        update_database_table(
            df_5min, f"{station.lower()}_{instrument_type}_5min", index=True
        )
        update_database_table(
            df_1h, f"{station.lower()}_{instrument_type}_1hour", index=True
        )
        update_database_table(
            df_group, f"{station.lower()}_{instrument_type}", index=False
        )


def update_database_table(df, table, index=False):
    """
    Method use to update database table, it first upload to
    a temporary table, which is then compared to the main table.

    Already available keys are deleted from the main table and all the temporary table appende to the main table.
    """

    # Generate a temporary table for each thread
    temporary_table_name = (
        "Temp" + multiprocessing.current_process().name.rsplit("-")[1] + table
    )
    # Upload to a temporary table
    df.to_sql(temporary_table_name, if_exists="replace", con=engine, index=index)

    # Connect to database
    conn = engine.connect()
    trans = conn.begin()

    try:
        # delete those rows that we are going to "upsert"
        engine.execute(
            f"delete from {table} where (time,target_depth) in (select time,target_depth from {temporary_table_name})"
        )

        # insert changed rows
        df.to_sql(table, con=engine, if_exists="append", index=index)
    except:
        trans.rollback()
        raise


def files_to_upload_to_database(process_folder, log_path, n_worker=5):
    """upload_data_to_database

    Runs through a dataset repository and identify each data files,
    parses it and matches it to the corresponding deployment_id
    within the instrument_log. Once parsed, the calibration correction
    is applied if available and the data binned to 5 minutes and 1 hour intervals.

    Finally, the resulting tables are uploaded to their corresponding database table.

    """

    # Load instrument log
    global df_log
    df_log = read_instrument_log(log_path)
    process_list = []
    # Review each files available within the raw-data directory
    for root, dir, files in os.walk(process_folder):
        # Ignore for now historical folder with only tidbits
        if not files:
            continue

        for file in files:
            # Ignore files with not the right extension
            file_extension = file.rsplit(".")[1]
            if file_extension not in ["csv", "MON", "txt"]:
                print(f"Ignore {root}/{file}")
                continue
            # Process file
            process_list.append(os.path.join(root, file))

    # Run a few files in parallel at the time
    pool = multiprocessing.Pool(n_worker)
    pool.map(process_instrument_data, process_list)
    pool.close()

    # TODO Connect back to database and delete temporary tables

    # TODO Add manual qc flags to the different tables


if __name__ == "__main__":
    # Read instrument log
    instrumnt_log_path = "instrument-log.csv"

    # Update database
    # files_to_upload_to_database("raw-data/20211110/CTD-Diver", instrumnt_log_path)
    # files_to_upload_to_database("raw-data/20211110/PME MiniDot", instrumnt_log_path)
    # files_to_upload_to_database("processed-data", instrumnt_log_path)
    files_to_upload_to_database("raw-data", instrumnt_log_path)
