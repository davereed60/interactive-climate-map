# Interactive Climate Temperature Change Map

An interactive web application showing global temperature changes over the past 20 years using multiple climate data sources to minimize bias.

## Features

🗺️ **Interactive Global Map**: Visualize temperature anomalies and trends worldwide
📈 **Time Series Analysis**: See how temperatures have changed from 2004-2024
🔍 **Multiple Data Sources**: Aggregates data from Open-Meteo, NOAA, ECMWF, and NASA
📊 **Regional Statistics**: Compare temperature trends across different regions
⚖️ **Bias Reduction**: Uses multiple sources to provide robust climate analysis

## Data Sources

- **Open-Meteo**: Free API aggregating NOAA, ECMWF, NASA data (80+ years)
- **NOAA Climate Data Online**: US government historical weather/climate data
- **ECMWF**: European Centre for Medium-Range Weather Forecasts
- **NASA Earth Observatory**: Satellite-based climate measurements

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Interactive Map**
   ```bash
   python run_climate_map.py
   ```

3. **Open in Browser**
   Navigate to `http://localhost:8050` to view the interactive map

## Application Components

### Main Files

- `run_climate_map.py` - Main application launcher
- `interactive_climate_map.py` - Web application with Dash/Plotly visualization
- `climate_data_collector.py` - Multi-source data collection system

### Key Features

**Temperature Anomalies View**: Shows how temperatures deviate from historical averages for any year 2004-2024

**Temperature Trends View**: Displays long-term warming/cooling trends across different regions

**Regional Analysis**: Time series charts showing temperature changes by geographic region

**Statistics Panel**: Real-time statistics including global temperature anomaly, warming trends, and regional variability

## Technical Architecture

- **Backend**: Python with multi-source climate data APIs
- **Visualization**: Plotly for interactive maps and charts
- **Web Framework**: Dash for real-time interactive web application
- **Data Processing**: Pandas/NumPy for climate data analysis
- **Geospatial**: Support for global temperature mapping

## Data Processing

The system calculates temperature anomalies by:
1. Collecting historical temperature data from multiple sources
2. Establishing baseline climatology (first 10 years of data)
3. Computing monthly temperature anomalies relative to baseline
4. Aggregating regional and global trends

## Bias Mitigation

- Uses multiple independent climate data sources
- Cross-validates temperature measurements
- Implements statistical outlier detection
- Provides source comparison capabilities

## Next Steps

- Add real-time data collection from NOAA and NASA APIs
- Implement additional climate variables (precipitation, sea level)
- Add export capabilities for climate data analysis
- Enhance bias detection algorithms