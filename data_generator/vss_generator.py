#!/usr/bin/env python3
"""
VSS Vehicle Data Generator
Generates 20 VSS data points every 2 seconds for 5 minutes
"""

import json
import random
import time
from datetime import datetime
from dataclasses import dataclass, asdict
import requests
from typing import Optional

@dataclass
class VehicleData:
    """VSS Vehicle Signal Specification data model"""
    timestamp: str
    # Use official VSS signal paths
    Vehicle_Speed: float  # km/h - Vehicle.Speed
    Vehicle_Powertrain_TractionBattery_StateOfCharge_Current: float  # % - Vehicle.Powertrain.TractionBattery.StateOfCharge.Current
    Vehicle_Powertrain_TractionBattery_CurrentPower: float  # kW - Vehicle.Powertrain.TractionBattery.CurrentPower
    Vehicle_Powertrain_TractionBattery_GrossCapacity: float  # kWh - Vehicle.Powertrain.TractionBattery.GrossCapacity
    Vehicle_Powertrain_TractionBattery_Range: float  # km - Vehicle.Powertrain.TractionBattery.Range
    Vehicle_CurrentLocation_Latitude: float  # Vehicle.CurrentLocation.Latitude
    Vehicle_CurrentLocation_Longitude: float  # Vehicle.CurrentLocation.Longitude
    Vehicle_CurrentLocation_DestinationLatitude: float  # Vehicle.CurrentLocation.DestinationLatitude
    Vehicle_CurrentLocation_DestinationLongitude: float  # Vehicle.CurrentLocation.DestinationLongitude
    Vehicle_CurrentLocation_DistanceToDestination: float  # km - Vehicle.CurrentLocation.DistanceToDestination
    Vehicle_Exterior_AirTemperature: float  # Celsius - Vehicle.Exterior.AirTemperature
    Vehicle_Powertrain_TractionBattery_Temperature_Average: float  # Celsius - Vehicle.Powertrain.TractionBattery.Temperature.Average
    Vehicle_Powertrain_TractionBattery_Charging_IsChargingCableConnected: bool  # Vehicle.Powertrain.TractionBattery.Charging.IsChargingCableConnected
    Vehicle_Powertrain_TractionBattery_Charging_ChargeCurrentRequest: float  # A - Vehicle.Powertrain.TractionBattery.Charging.ChargeCurrentRequest
    Vehicle_TraveledDistance: float  # km - Vehicle.TraveledDistance
    Vehicle_TripMeterReading: float  # km - Vehicle.TripMeterReading
    Vehicle_AverageSpeed: float  # km/h - Vehicle.AverageSpeed
    Vehicle_Acceleration_Longitudinal: float  # m/s² - Vehicle.Acceleration.Longitudinal
    Vehicle_Chassis_Brake_IsDriverEmergencyBrakingDetected: bool  # Vehicle.Chassis.Brake.IsDriverEmergencyBrakingDetected
    Vehicle_Powertrain_Transmission_CurrentGear: int  # Vehicle.Powertrain.Transmission.CurrentGear
    Vehicle_Powertrain_TractionBattery_StateOfCharge_EstimatedArrival: float  # % - Vehicle.Powertrain.TractionBattery.StateOfCharge.EstimatedArrival


class VSSDataGenerator:
    def __init__(self, ekuiper_url: str = "http://ekuiper:10081/vehicle_data"):
        self.ekuiper_url = ekuiper_url  # Data endpoint
        # Extract REST API URL (port 9081) from data URL (port 10081)
        self.rest_api_url = ekuiper_url.replace(':10081', ':9081').rsplit('/', 1)[0]
        
        # Initial position (example: San Francisco)
        self.current_lat = 37.7749
        self.current_lon = -122.4194
        
        # Destination (example: San Jose - ~80km away)
        self.dest_lat = 37.3382
        self.dest_lon = -121.8863
        
        # Vehicle state
        self.soc = 85.0  # Start at 85%
        self.odometer = 15234.5
        self.trip_distance = 0.0
        self.speed = 0.0
        self.battery_capacity = 75.0  # kWh
        
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Simple distance calculation (approximation)"""
        # Simplified: ~111km per degree latitude, varies for longitude
        lat_diff = abs(lat2 - lat1) * 111
        lon_diff = abs(lon2 - lon1) * 111 * 0.7  # Rough correction for longitude
        return (lat_diff**2 + lon_diff**2)**0.5
    
    def calculate_estimated_arrival_soc(self, current_soc: float, consumption: float, 
                                       distance: float, speed: float) -> float:
        """Calculate estimated SoC at destination"""
        if speed == 0:
            return current_soc
        
        # Energy needed for distance
        energy_needed = (consumption / 100) * distance  # kWh
        
        # Account for speed - higher speed = more consumption
        speed_factor = 1.0 + (max(0, speed - 90) * 0.01)  # +1% consumption per km/h over 90
        energy_needed *= speed_factor
        
        # Convert to percentage
        soc_drain = (energy_needed / self.battery_capacity) * 100
        
        return max(0, current_soc - soc_drain)
    
    def generate_data_point(self) -> VehicleData:
        """Generate a single VSS data point with realistic variations"""
        
        # Simulate driving behavior
        if random.random() < 0.7:  # 70% chance of moving
            self.speed = min(120, max(0, self.speed + random.uniform(-10, 15)))
        else:
            self.speed = max(0, self.speed - random.uniform(5, 20))
        
        # Consumption varies with speed
        if self.speed < 50:
            base_consumption = random.uniform(12, 16)
        elif self.speed < 90:
            base_consumption = random.uniform(15, 20)
        else:
            base_consumption = random.uniform(22, 30)
        
        current_consumption = base_consumption + random.uniform(-2, 2)
        
        # Update SoC based on consumption (scaled down for demo)
        if self.speed > 0:
            # Energy used in last 2 seconds (scaled down 10x for demo)
            distance_traveled = (self.speed / 3600) * 2  # km in 2 seconds
            energy_used = (current_consumption / 100) * distance_traveled * 0.1  # 10x slower drain
            soc_drain = (energy_used / self.battery_capacity) * 100
            self.soc = max(0, self.soc - soc_drain)
            
            # Update position (simplified)
            self.current_lat += random.uniform(-0.001, 0.001)
            self.current_lon += random.uniform(-0.001, 0.001)
            self.trip_distance += distance_traveled
            self.odometer += distance_traveled
        
        distance_to_dest = self.calculate_distance(
            self.current_lat, self.current_lon,
            self.dest_lat, self.dest_lon
        )
        
        estimated_range = (self.soc / 100) * self.battery_capacity / (current_consumption / 100)
        
        estimated_arrival_soc = self.calculate_estimated_arrival_soc(
            self.soc, current_consumption, distance_to_dest, self.speed
        )
        
        charging_status = "not_charging"
        if self.soc < 20 and self.speed < 5:
            charging_status = "fast_charging"
        elif self.soc < 30 and self.speed < 5:
            charging_status = "charging"
        
        return VehicleData(
            timestamp=datetime.utcnow().isoformat() + "Z",
            Vehicle_Speed=round(self.speed, 2),
            Vehicle_Powertrain_TractionBattery_StateOfCharge_Current=round(self.soc, 2),
            Vehicle_Powertrain_TractionBattery_CurrentPower=round(current_consumption, 2),
            Vehicle_Powertrain_TractionBattery_GrossCapacity=self.battery_capacity,
            Vehicle_Powertrain_TractionBattery_Range=round(estimated_range, 2),
            Vehicle_CurrentLocation_Latitude=round(self.current_lat, 6),
            Vehicle_CurrentLocation_Longitude=round(self.current_lon, 6),
            Vehicle_CurrentLocation_DestinationLatitude=self.dest_lat,
            Vehicle_CurrentLocation_DestinationLongitude=self.dest_lon,
            Vehicle_CurrentLocation_DistanceToDestination=round(distance_to_dest, 2),
            Vehicle_Exterior_AirTemperature=round(random.uniform(15, 30), 1),
            Vehicle_Powertrain_TractionBattery_Temperature_Average=round(random.uniform(20, 45), 1),
            Vehicle_Powertrain_TractionBattery_Charging_IsChargingCableConnected=(self.soc < 30 and self.speed < 5),
            Vehicle_Powertrain_TractionBattery_Charging_ChargeCurrentRequest=round(random.uniform(0, 250) if self.soc < 30 and self.speed < 5 else 0, 1),
            Vehicle_TraveledDistance=round(self.odometer, 1),
            Vehicle_TripMeterReading=round(self.trip_distance, 2),
            Vehicle_AverageSpeed=round(self.trip_distance / (time.time() - start_time) * 3600 if self.trip_distance > 0 else 0, 2),
            Vehicle_Acceleration_Longitudinal=round(random.uniform(-2, 2), 2),
            Vehicle_Chassis_Brake_IsDriverEmergencyBrakingDetected=(self.speed < 30 and random.random() < 0.3),
            Vehicle_Powertrain_Transmission_CurrentGear=0 if self.speed < 5 else (1 if self.speed < 30 else (2 if self.speed < 60 else 3)),
            Vehicle_Powertrain_TractionBattery_StateOfCharge_EstimatedArrival=round(estimated_arrival_soc, 2)
        )
    
    def send_to_ekuiper(self, data: VehicleData) -> bool:
        """Send data point to eKuiper via REST API"""
        try:
            response = requests.post(
                self.ekuiper_url,
                json=asdict(data),
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            response.raise_for_status()
            return True
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                # Stream doesn't exist, try to create it
                print(f"Stream not found, creating it...")
                self.create_stream()
                # Retry sending
                try:
                    response = requests.post(self.ekuiper_url, json=asdict(data), 
                                           headers={"Content-Type": "application/json"}, timeout=5)
                    response.raise_for_status()
                    return True
                except Exception as retry_err:
                    print(f"Retry failed: {retry_err}")
                    return False
            print(f"HTTP Error {e.response.status_code}: {e.response.text[:200]}")
            return False
        except requests.exceptions.RequestException as e:
            print(f"Error sending to eKuiper: {e}")
            return False
            return False
    
    def create_stream(self):
        """Create eKuiper stream if it doesn't exist"""
        try:
            create_url = f"{self.rest_api_url}/streams"
            
            stream_def = {
                "sql": "CREATE STREAM vehicle_data() WITH (TYPE=\"httppush\", DATASOURCE=\"/vehicle_data\", FORMAT=\"json\")"
            }
            
            response = requests.post(create_url, json=stream_def, timeout=5)
            if response.status_code in [200, 201]:
                print(f"✓ Stream created successfully")
            elif response.status_code == 400 and "already exists" in response.text:
                print(f"✓ Stream already exists")
            else:
                print(f"Stream creation response: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Failed to create stream: {e}")
    
    def create_rules(self):
        """Create eKuiper rules for processing vehicle data"""
        try:
            base_url = self.ekuiper_url.split('/streams/')[0]
            
            rules_url = f"{self.rest_api_url}/rules"
            rule1 = {
                "id": "low_soc_alert",
                "sql": "SELECT * FROM vehicle_data WHERE Vehicle_Powertrain_TractionBattery_StateOfCharge_EstimatedArrival < 20",
                "actions": [
                    {
                        "rest": {
                            "url": "http://event-processor:8000/charging-event",
                            "method": "POST",
                            "sendSingle": True
                        }
                    },
                    {"log": {}}
                ]
            }
            
            # Rule 2: High Speed Warning
            rule2 = {
                "id": "high_speed_warning",
                "sql": "SELECT * FROM vehicle_data WHERE Vehicle_Powertrain_TractionBattery_StateOfCharge_EstimatedArrival < 30 AND Vehicle_Speed > 100",
                "actions": [
                    {
                        "rest": {
                            "url": "http://event-processor:8000/speed-recommendation",
                            "method": "POST",
                            "sendSingle": True
                        }
                    },
                    {"log": {}}
                ]
            }
            
            # Rule 3: Range Deficit
            rule3 = {
                "id": "range_deficit",
                "sql": "SELECT * FROM vehicle_data WHERE Vehicle_Powertrain_TractionBattery_Range < Vehicle_CurrentLocation_DistanceToDestination",
                "actions": [
                    {
                        "rest": {
                            "url": "http://event-processor:8000/range-alert",
                            "method": "POST",
                            "sendSingle": True
                        }
                    },
                    {"log": {}}
                ]
            }
            
            for rule in [rule1, rule2, rule3]:
                try:
                    response = requests.post(
                        rules_url,
                        json=rule,
                        timeout=5
                    )
                    if response.status_code in [200, 201]:
                        print(f"✓ Rule '{rule['id']}' created")
                    elif response.status_code == 400 and "already exists" in response.text:
                        print(f"✓ Rule '{rule['id']}' already exists")
                    else:
                        print(f"Rule '{rule['id']}' response: {response.status_code}")
                except Exception as e:
                    print(f"Failed to create rule '{rule['id']}': {e}")
                    
        except Exception as e:
            print(f"Failed to create rules: {e}")
    
    def run(self, interval_seconds: int = 2):
        """Run the data generator continuously"""
        global start_time
        start_time = time.time()
        
        print(f"🚗 Starting VSS Data Generator")
        print(f"📊 Generating data every {interval_seconds}s continuously")
        print(f"🎯 Sending to: {self.ekuiper_url}")
        print("=" * 70)
        
        # Wait for eKuiper to be ready
        print("⏳ Waiting for eKuiper to be ready...")
        time.sleep(10)
        
        # Create stream
        self.create_stream()
        
        # Create rules
        self.create_rules()
        
        count = 0
        try:
            while True:  # Run forever
                data = self.generate_data_point()
                
                # Send to eKuiper
                success = self.send_to_ekuiper(data)
                
                count += 1
                status = "✓" if success else "✗"
                print(f"{status} [{count}] SoC: {data.Vehicle_Powertrain_TractionBattery_StateOfCharge_Current:5.2f}% | Speed: {data.Vehicle_Speed:6.2f} km/h | "
                      f"Range: {data.Vehicle_Powertrain_TractionBattery_Range:6.2f} km | Arrival SoC: {data.Vehicle_Powertrain_TractionBattery_StateOfCharge_EstimatedArrival:5.2f}%")
                
                # Warning if low SoC predicted at arrival
                if data.Vehicle_Powertrain_TractionBattery_StateOfCharge_EstimatedArrival < 20:
                    print(f"  ⚠️  LOW SoC WARNING: Only {data.Vehicle_Powertrain_TractionBattery_StateOfCharge_EstimatedArrival:.1f}% at destination!")
                
                time.sleep(interval_seconds)
        except KeyboardInterrupt:
            print("\n" + "=" * 70)
            print(f"✅ Stopped: Generated {count} data points")



if __name__ == "__main__":
    import os
    
    # Allow override via environment variable
    ekuiper_url = os.getenv('EKUIPER_URL', 'http://ekuiper:10081/vehicle_data')
    interval = int(os.getenv('INTERVAL_SECONDS', '1'))
    
    generator = VSSDataGenerator(ekuiper_url=ekuiper_url)
    generator.run(interval_seconds=interval)  # Run continuously
