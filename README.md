# Weather Tracker Project

A Python based application that automates weather tracking, data parsing, and advanced multi panel visual analysis.

# Features
* Geocoding Search: Dynamically fetches latitude and longitude coordinates for any inputted city.
* Automated Data Retrieval: Pulls full 7 day meteorological data directly via the Open Meteo API.
* Persistent Local Logging: Automatically archives raw payloads into `weather_data.json` and clean tabular rows into `weather_data.csv`.
* Advanced Dual Plot Visualization: Generates a high-resolution canvas mapping temperature ranges, weekly averages, max wind speeds, and precipitation trends side by side.

# Requirements
Before running the script, ensure you have the required external libraries installed:
pip install requests matplotlib