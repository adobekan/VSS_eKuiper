#!/bin/bash

echo "🚀 Setting up eKuiper stream and rules..."

# Wait for eKuiper to be ready
sleep 5

# Create stream
curl -X POST http://localhost:9081/streams \
  -H "Content-Type: application/json" \
  -d '{
    "sql": "CREATE STREAM vehicle_data() WITH (TYPE=\"httppull\", DATASOURCE=\"http://data-generator:8080/data\", FORMAT=\"json\", INTERVAL=\"2000\")"
  }'

# Create low SoC alert rule
curl -X POST http://localhost:9081/rules \
  -H "Content-Type: application/json" \
  -d @ekuiper/rules/low_soc_alert.json \
  --data-urlencode "id=low_soc_alert"

# Create high speed warning rule
curl -X POST http://localhost:9081/rules \
  -H "Content-Type: application/json" \
  -d @ekuiper/rules/high_speed_warning.json \
  --data-urlencode "id=high_speed_warning"

# Create range deficit rule
curl -X POST http://localhost:9081/rules \
  -H "Content-Type: application/json" \
  -d @ekuiper/rules/range_deficit.json \
  --data-urlencode "id=range_deficit"

echo "✅ eKuiper setup complete!"
