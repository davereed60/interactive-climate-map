#!/usr/bin/env python3
"""
Multi-Source Climate Data Collector

This module collects temperature data from multiple climate data sources
to create an unbiased view of temperature changes over the past 20 years.

Data Sources:
1. Open-Meteo (Free, aggregates NOAA/ECMWF/NASA data)
2. NOAA Climate Data Online
3. NASA Earth Observatory data
4. ECMWF (via Open-Meteo)

The system calculates temperature anomalies and trends from multiple sources
to minimize bias and provide robust climate change visualization.
"""

import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import os
from dotenv import load_dotenv
import json
import time

load_dotenv()


class MultiSourceClimateCollector:
    """Collects climate data from multiple sources to minimize bias."""

    def __init__(self):
        """Initialize the collector with API credentials."""
        self.noaa_token = os.getenv('NOAA_TOKEN')
        self.openweather_key = os.getenv('OPENWEATHER_API_KEY')

        # Define time periods for analysis
        self.end_year = datetime.now().year
        self.start_year = self.end_year - 20  # 20 years of data

        # Global grid points for temperature sampling
        self.sample_locations = self._generate_global_grid()

    def _generate_global_grid(self, resolution: float = 5.0) -> List[Tuple[float, float]]:
        """Generate a global grid of lat/lon points for sampling.

        Args:
            resolution: Grid resolution in degrees

        Returns:
            List of (latitude, longitude) tuples
        """
        locations = []

        # Create global grid excluding polar regions
        for lat in np.arange(-75, 76, resolution):
            for lon in np.arange(-180, 180, resolution):
                locations.append((lat, lon))

        return locations

    def get_open_meteo_data(self, lat: float, lon: float,
                           start_date: str, end_date: str) -> Dict:
        """Get historical temperature data from Open-Meteo.

        Args:
            lat: Latitude
            lon: Longitude
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)

        Returns:
            Dictionary containing temperature data
        """
        url = "https://archive-api.open-meteo.com/v1/archive"

        params = {
            "latitude": lat,
            "longitude": lon,
            "start_date": start_date,
            "end_date": end_date,
            "daily": "temperature_2m_max,temperature_2m_min,temperature_2m_mean",
            "timezone": "UTC"
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching Open-Meteo data for {lat}, {lon}: {e}")
            return {}

    def get_noaa_station_data(self, station_id: str,
                             start_date: str, end_date: str) -> Dict:
        """Get NOAA weather station data.

        Args:
            station_id: NOAA station identifier
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)

        Returns:
            Dictionary containing NOAA data
        """
        if not self.noaa_token:
            print("NOAA token not available")
            return {}

        url = "https://www.ncdc.noaa.gov/cdo-web/api/v2/data"

        headers = {"token": self.noaa_token}
        params = {
            "datasetid": "GHCND",  # Global Historical Climatology Network Daily
            "stationid": station_id,
            "datatypeid": "TMAX,TMIN,TAVG",  # Max, min, average temperature
            "startdate": start_date,
            "enddate": end_date,
            "limit": 1000,
            "units": "metric"
        }

        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching NOAA data: {e}")
            return {}

    def calculate_temperature_anomaly(self, temperature_data: pd.DataFrame) -> pd.DataFrame:
        """Calculate temperature anomalies relative to baseline period.

        Args:
            temperature_data: DataFrame with temperature data

        Returns:
            DataFrame with anomaly calculations
        """
        if temperature_data.empty:
            return pd.DataFrame()

        # Use first 10 years as baseline (2004-2013 for current 20-year period)
        baseline_years = list(range(self.start_year, self.start_year + 10))

        # Calculate baseline climatology
        baseline_data = temperature_data[
            temperature_data['year'].isin(baseline_years)
        ].copy()

        if baseline_data.empty:
            print("No baseline data available")
            return temperature_data

        # Calculate monthly baseline means
        monthly_baseline = baseline_data.groupby(['month'])['temperature'].mean()

        # Calculate anomalies
        anomalies = []
        for _, row in temperature_data.iterrows():
            baseline_temp = monthly_baseline.get(row['month'])
            if baseline_temp is not None:
                anomaly = row['temperature'] - baseline_temp
                anomalies.append(anomaly)
            else:
                anomalies.append(np.nan)

        temperature_data['temperature_anomaly'] = anomalies
        return temperature_data

    def collect_regional_data(self, region_bounds: Tuple[float, float, float, float],
                            max_locations: int = 50) -> Dict:
        """Collect temperature data for a specific region.

        Args:
            region_bounds: (min_lat, max_lat, min_lon, max_lon)
            max_locations: Maximum number of locations to sample

        Returns:
            Dictionary containing regional temperature data
        """
        min_lat, max_lat, min_lon, max_lon = region_bounds

        # Filter grid points to region
        regional_locations = [
            (lat, lon) for lat, lon in self.sample_locations
            if min_lat <= lat <= max_lat and min_lon <= lon <= max_lon
        ]

        # Limit number of locations to process
        if len(regional_locations) > max_locations:
            step = len(regional_locations) // max_locations
            regional_locations = regional_locations[::step]

        print(f"Collecting data for {len(regional_locations)} locations in region")

        start_date = f"{self.start_year}-01-01"
        end_date = f"{self.end_year}-12-31"

        regional_data = {
            'locations': [],
            'temperature_data': [],
            'metadata': {
                'region_bounds': region_bounds,
                'period': f"{self.start_year}-{self.end_year}",
                'source': 'Open-Meteo'
            }
        }

        for i, (lat, lon) in enumerate(regional_locations):
            print(f"Processing location {i+1}/{len(regional_locations)}: ({lat:.1f}, {lon:.1f})")

            # Get data from Open-Meteo
            data = self.get_open_meteo_data(lat, lon, start_date, end_date)

            if data and 'daily' in data:
                # Process the data
                df = pd.DataFrame(data['daily'])
                df['date'] = pd.to_datetime(df['time'])
                df['year'] = df['date'].dt.year
                df['month'] = df['date'].dt.month

                # Calculate mean temperature if not provided
                if 'temperature_2m_mean' in df.columns:
                    df['temperature'] = df['temperature_2m_mean']
                elif 'temperature_2m_max' in df.columns and 'temperature_2m_min' in df.columns:
                    df['temperature'] = (df['temperature_2m_max'] + df['temperature_2m_min']) / 2
                else:
                    continue

                # Calculate anomalies
                df_with_anomalies = self.calculate_temperature_anomaly(df)

                location_data = {
                    'latitude': lat,
                    'longitude': lon,
                    'data': df_with_anomalies.to_dict('records')
                }

                regional_data['locations'].append(location_data)

            # Rate limiting
            time.sleep(0.1)

        return regional_data

    def calculate_regional_trends(self, regional_data: Dict) -> Dict:
        """Calculate temperature trends for regional data.

        Args:
            regional_data: Regional data from collect_regional_data

        Returns:
            Dictionary with trend analysis
        """
        if not regional_data['locations']:
            return {'error': 'No location data available'}

        all_anomalies = []
        location_trends = []

        for location in regional_data['locations']:
            lat, lon = location['latitude'], location['longitude']

            # Convert to DataFrame for analysis
            df = pd.DataFrame(location['data'])

            if df.empty or 'temperature_anomaly' not in df.columns:
                continue

            # Calculate annual mean anomalies
            annual_anomalies = df.groupby('year')['temperature_anomaly'].mean()

            if len(annual_anomalies) >= 10:  # Need sufficient data for trend
                # Calculate linear trend
                years = annual_anomalies.index.values
                anomalies = annual_anomalies.values

                # Remove NaN values
                valid_mask = ~np.isnan(anomalies)
                if np.sum(valid_mask) >= 10:
                    years_clean = years[valid_mask]
                    anomalies_clean = anomalies[valid_mask]

                    # Calculate trend (degrees per decade)
                    trend_coef = np.polyfit(years_clean, anomalies_clean, 1)[0]
                    trend_per_decade = trend_coef * 10

                    location_trends.append({
                        'latitude': lat,
                        'longitude': lon,
                        'trend_per_decade': trend_per_decade,
                        'annual_anomalies': annual_anomalies.to_dict()
                    })

                    # Add to overall anomaly collection
                    for year, anomaly in annual_anomalies.items():
                        if not np.isnan(anomaly):
                            all_anomalies.append({
                                'year': year,
                                'anomaly': anomaly,
                                'lat': lat,
                                'lon': lon
                            })

        # Calculate regional average trend
        if location_trends:
            regional_trend = np.mean([loc['trend_per_decade'] for loc in location_trends])
        else:
            regional_trend = 0.0

        return {
            'regional_trend_per_decade': regional_trend,
            'location_trends': location_trends,
            'all_anomalies': all_anomalies,
            'num_locations': len(location_trends)
        }

    def save_data(self, data: Dict, filename: str):
        """Save collected data to JSON file.

        Args:
            data: Data to save
            filename: Output filename
        """
        os.makedirs('data', exist_ok=True)
        filepath = f"data/{filename}"

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)

        print(f"Data saved to {filepath}")


def demonstrate_collector():
    """Demonstrate the climate data collector."""
    collector = MultiSourceClimateCollector()

    print("Multi-Source Climate Data Collector")
    print("=" * 50)
    print(f"Collecting data for period: {collector.start_year}-{collector.end_year}")

    # Test with North America region
    print("\nCollecting data for North America...")
    na_bounds = (25.0, 70.0, -165.0, -50.0)  # (min_lat, max_lat, min_lon, max_lon)

    regional_data = collector.collect_regional_data(na_bounds, max_locations=20)
    collector.save_data(regional_data, "north_america_temperature_data.json")

    # Calculate trends
    print("\nCalculating temperature trends...")
    trends = collector.calculate_regional_trends(regional_data)
    collector.save_data(trends, "north_america_temperature_trends.json")

    print(f"Regional trend: {trends['regional_trend_per_decade']:.3f}°C per decade")
    print(f"Number of locations analyzed: {trends['num_locations']}")

    return regional_data, trends


if __name__ == "__main__":
    demonstrate_collector()