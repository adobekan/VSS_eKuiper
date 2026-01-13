# VSS Vehicle Data Processing with eKuiper

A real-time vehicle data processing system using Vehicle Signal Specification (VSS) data and eKuiper stream processing engine. The system generates vehicle telemetry data, processes it through eKuiper rules to detect low battery conditions, and sends charging recommendations to subscribers.

## 🎯 Overview

This project simulates a vehicle data pipeline that:
1. **Generates** 20 VSS data points every 2 seconds (speed, SoC, consumption, GPS, etc.)
2. **Processes** data through eKuiper stream processing rules
3. **Detects** low State of Charge (SoC) conditions and range deficits
4. **Calculates** if vehicle will reach destination based on current consumption and speed
5. **Recommends** charging stations and nearby restaurants
6. **Delivers** events to Python subscriber client

## 🏗️ Architecture

```
┌─────────────────┐
│  VSS Data       │  Generates 20 data points every 1s
│  Generator      │  (speed, SoC, range, GPS, etc.)
│  (Python)       │
└────────┬────────┘
         │ HTTP POST
         ▼
┌─────────────────┐
│   eKuiper        │  Stream Processing Engine
│   Rules Engine   │  - Low SoC alert (< 20%)
│                 │  - High speed warning (> 100 km/h)
│                 │  - Range deficit detection
└────────┬────────┘
         │ REST API
         ▼
┌─────────────────┐
│  Event          │  Processes & forwards events
│  Processor      │
│  (Flask)        │
└────────┬────────┘
         │ HTTP POST
         ▼
┌─────────────────┐
│  Python         │  Displays charging recommendations
│  Subscriber     │  Shows nearby stations & restaurants
└─────────────────┘
```

## 📊 Data Points (VSS Signals)

| VSS Signal Path | Description | Unit |
|-----------------|-------------|------|
| Vehicle.Speed | Current vehicle speed | km/h |
| Vehicle.Powertrain.TractionBattery.StateOfCharge.Current | State of Charge | % |
| Vehicle.Powertrain.TractionBattery.CurrentPower | Current power consumption | kW |
| Vehicle.Powertrain.TractionBattery.GrossCapacity | Total battery capacity | kWh |
| Vehicle.Powertrain.TractionBattery.Range | Estimated remaining range | km |
| Vehicle.CurrentLocation.Latitude | Current GPS latitude | degrees |
| Vehicle.CurrentLocation.Longitude | Current GPS longitude | degrees |
| Vehicle.CurrentLocation.DestinationLatitude | Destination latitude | degrees |
| Vehicle.CurrentLocation.DestinationLongitude | Destination longitude | degrees |
| Vehicle.CurrentLocation.DistanceToDestination | Distance to destination | km |
| Vehicle.Exterior.AirTemperature | Ambient air temperature | °C |
| Vehicle.Powertrain.TractionBattery.Temperature.Average | Battery pack temperature | °C |
| Vehicle.Powertrain.TractionBattery.Charging.IsChargingCableConnected | Charging cable connected | boolean |
| Vehicle.Powertrain.TractionBattery.Charging.ChargeCurrentRequest | Charge current request | A |
| Vehicle.TraveledDistance | Total distance traveled (odometer) | km |
| Vehicle.TripMeterReading | Current trip distance | km |
| Vehicle.AverageSpeed | Average trip speed | km/h |
| Vehicle.Acceleration.Longitudinal | Longitudinal acceleration | m/s² |
| Vehicle.Chassis.Brake.IsDriverEmergencyBrakingDetected | Emergency braking detected | boolean |
| Vehicle.Powertrain.Transmission.CurrentGear | Current gear position | integer |
| **Vehicle.Powertrain.TractionBattery.StateOfCharge.EstimatedArrival** | **Predicted SoC at destination** | **%** |

## 🚀 Quick Start

### Prerequisites

- **Docker** & Docker Compose **OR Podman** & podman-compose
- (Optional) Python 3.11+ for local development

### 1. Start the System

**Using Docker:**
```bash
docker-compose up --build
```

**Using Podman:**
```bash
podman-compose up --build
```

This will start:
- **eKuiper** (port 9081) - Stream processing engine
- **Mosquitto** (port 1883) - MQTT broker
- **Event Processor** (port 8000) - Event handler
- **Data Generator** - VSS data simulator (runs for 5 minutes)
**Using Docker:**
```bash
docker logs -f subscriber
```

**Using Podman:**
```bash
podman
### 2. Monitor the Output

Watch the subscriber logs to see charging recommendations:

```bash
docker logs -f subscriber
```

You'll see real-time recommendations like:

```
🔋 CHARGING RECOMMENDATION RECEIVED
📅 2026-01-13 14:30:45
================================================================================
📍 Current Status:
   • State of Charge: 45.2%
   • Estimated Range: 98.4 km
   • Current Speed: 95.5 km/h
   • Distance to Destination: 67.3 km

⚠️  Predicted Arrival SoC: 15.8%
   ⚠️  WARNING: Very low battery at arrival. Charging strongly recommended.

💡 Recommendations:
   • Charge to 80% (need +34.8%)
   • Fast Charging: ~17 minutes
   • Normal Charging: ~70 minutes

🔌 Nearby Charging Stations:
   1. Tesla Supercharger - Downtown
      📏 2.3 km away | ⚡ Fast | 🅿️  8 spots available
   2. ChargePoint Station
      📏 3.7 km away | ⚡ Normal | 🅿️  4 spots available

🍽️  Restaurants Near Charging Stations:
   • The Blue Café (Italian)
     ⭐ 4.5/5 | 📏 0.2 km from Station #1
   • Green Garden (Vegan)
     ⭐ 4.7/5 | 📏 0.1 km from Station #1
```

### 3. View eKuiper Dashboard

Access the eKuiper management console:
```
http://localhost:9081
```

## 🔧 Configuration

### eKuiper Rules

Located in `ekuiper/rules/`:

WHERE Vehicle_Powertrain_TractionBattery_StateOfCharge_EstimatedArrival < 20
```

**2. High Speed Warning** (`high_speed_warning.json`)
```sql
SELECT * FROM vehicle_data 
WHERE Vehicle_Powertrain_TractionBattery_StateOfCharge_EstimatedArrival < 30 
  AND Vehicle_Speed > 100
```

**3. Range Deficit** (`range_deficit.json`)
```sql
SELECT * FROM vehicle_data 
WHERE Vehicle_Powertrain_TractionBattery_Range < Vehicle_CurrentLocation_DistanceToDjson`)
```sql
SELECT * FROM vehicle_data 
WHERE estimated_range < distance_to_destination
```

### Modify Data Generation

Edit `data_generator/vss_generator.py`:

```python
# Change duration (default: 5 minutes)
generator.run(duration_seconds=600, interval_seconds=2)

# Change update interval (default: 2 seconds)
generator.run(duration_seconds=300, interval_seconds=5)
```

## 📁 Project Structure

```
ekuiper_test/
├── .github/
│   └── copilot-instructions.md
├── data_generator/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── vss_generator.py          # VSS data generator
├── ekuiper/
│   ├── rules/
│   │   ├── low_soc_alert.json    # SoC < 20% alert
│   │   ├── high_speed_warning.json
│   │   └── range_deficit.json
│   └── schemas/
│       └── vss_schema.json       # VSS data model
├── event_processor/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py                    # Flask event processor
├── subscriber/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── event_subscriber.py       # Python event client
├── mosquitto/
│   └── config/
│       └── mosquitto.conf
├── scripts/
│   └── setup_ekuiper.sh          # eKuiper initialization
├── docker-compose.yml
└── README.md
```

## 🧪 Testing

### Run Data Generator Locally

If running outside Docker/Podman, use localhost:

```bash
cd data_generator
pip install -r requirements.txt
export EKUIPER_URL=http://localhost:9081/streams/vehicle_data/vss
python vss_generator.py
```

**Note**: Inside containers, use service name `http://ekuiper:9081` instead of `localhost`.

### Run Subscriber in Demo Mode

```bash
cd subscriber
pip install -r requirements.txt
python event_subscriber.py --demo
```

### Test eKuiper Rules

```bash
# Check stream status
curl http://localhost:9081/streams/vehicle_data

# Check rules status
curl http://localhost:9081/rules

# Get rule metrics
curl http://localhost:9081/rules/low_soc_alert/status
```

## 🎯 Use Case: SoC Calculation

The system calculates if the vehicle will reach its destination using:

```python
estimated_arrival_soc = current_soc - (energy_needed / battery_capacity * 100)

where:
  energy_needed = (consumption / 100) * distance * speed_factor
  speed_factor = 1.0 + (max(0, speed - 90) * 0.01)
```

**Speed Impact**: Driving faster than 90 km/h increases consumption by ~1% per km/h over 90.

**Example**:
- Current SoC: 50%
- Speed: 110 km/h (20 km/h over optimal)
- Distance: 60 km
- Consumption: 20 kWh/100km
- Speed penalty: 20% additional consumption
- **Result**: Estimated arrival SoC = 18% → **Charging recommended!**

## 🛠️ Development

### Add New Rule

1. Create rule JSON in `ekuiper/rules/my_rule.json`
2. Define SQL query and actions
3. Restart eKuiper or use REST API:

```bash
curl -X POST http://localhost:9081/rules \
  -H "Content-Type: application/json" \
  -d @ekuiper/rules/my_rule.json \
  --data-urlencode "id=my_rule"
```

### Extend VSS Data Points

Add new signals in `data_generator/vss_generator.py`:

```python
@dataclass
class VehicleData:
    # ... existing fields ...
    tire_pressure_fl: float  # Front left tire pressure
    tire_pressure_fr: float  # Front right tire pressure
```

Update schema in `ekuiper/schemas/vss_schema.json`.

## 📚 Documentation

- [eKuiper Documentation](https://ekuiper.org/docs/en/latest/)
- [VSS Specification](https://covesa.github.io/vehicle_signal_specification/)
- [MQTT Protocol](https://mqtt.org/)
 (Docker)
docker logs data-generator

# Check data generator logs (Podman)
podman logs data-generator

# Verify eKuiper stream
curl http://localhost:9081/streams/vehicle_data
```

### No events in subscriber

```bash
# Check event processor (Docker)
docker logs event-processor

# Check event processor (Podman)
podman

### No events in subscriber

```bash
# Check event processor
docker logs event-processor

# Verify rules are active
curl http://localhost:9081/rules
```

### Port conflicts

Edit `docker-compose.yml` to change port mappings:
```yaml
ports:
  - "9082:9081"  # Change 9081 to 9082
```

## 📄 License

MIT

## 🙏 Acknowledgments

- Built with [eKuiper](https://ekuiper.org/) by LF Edge
- VSS specification by [COVESA](https://covesa.github.io/)
