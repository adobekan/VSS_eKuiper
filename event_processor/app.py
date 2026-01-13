#!/usr/bin/env python3
"""
Event Processor - Receives events from eKuiper rules and sends to subscribers
"""

from flask import Flask, request, jsonify
import json
import requests
from datetime import datetime

app = Flask(__name__)

# Store events for subscribers to poll
events_buffer = []
MAX_BUFFER_SIZE = 100

SUBSCRIBER_URL = "http://subscriber:8001/event"


@app.route('/charging-event', methods=['POST'])
def charging_event():
    """Handle low SoC charging events"""
    data = request.json
    
    event = {
        "event_type": "charging_recommendation",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "urgency": "high" if data.get('estimated_arrival_soc', 100) < 10 else "medium",
        "data": data
    }
    
    print(f"🔋 Charging Event: SoC {data.get('soc')}% → Est. Arrival {data.get('estimated_arrival_soc')}%")
    
    # Add to buffer
    events_buffer.append(event)
    if len(events_buffer) > MAX_BUFFER_SIZE:
        events_buffer.pop(0)
    
    # Forward to subscriber (if available)
    try:
        requests.post(SUBSCRIBER_URL, json=event, timeout=2)
    except:
        pass  # Subscriber might not be running
    
    return jsonify({"status": "ok", "event_id": len(events_buffer)})


@app.route('/speed-recommendation', methods=['POST'])
def speed_recommendation():
    """Handle high speed warnings"""
    data = request.json
    
    event = {
        "event_type": "speed_optimization",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "urgency": "medium",
        "data": data,
        "recommendation": f"Reduce speed from {data.get('speed', 0):.0f} km/h to 90 km/h to improve range"
    }
    
    print(f"🚗 Speed Warning: {data.get('speed')}km/h at {data.get('soc')}% SoC")
    
    events_buffer.append(event)
    if len(events_buffer) > MAX_BUFFER_SIZE:
        events_buffer.pop(0)
    
    try:
        requests.post(SUBSCRIBER_URL, json=event, timeout=2)
    except:
        pass
    
    return jsonify({"status": "ok"})


@app.route('/range-alert', methods=['POST'])
def range_alert():
    """Handle range deficit alerts"""
    data = request.json
    
    event = {
        "event_type": "range_alert",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "urgency": data.get('urgency_level', 'INFO').lower(),
        "data": data,
        "message": f"Estimated range ({data.get('estimated_range', 0):.1f} km) less than distance to destination ({data.get('distance_to_destination', 0):.1f} km)"
    }
    
    print(f"⚠️  Range Alert: {data.get('urgency_level')} - Range deficit detected")
    
    events_buffer.append(event)
    if len(events_buffer) > MAX_BUFFER_SIZE:
        events_buffer.pop(0)
    
    try:
        requests.post(SUBSCRIBER_URL, json=event, timeout=2)
    except:
        pass
    
    return jsonify({"status": "ok"})


@app.route('/events', methods=['GET'])
def get_events():
    """Endpoint for polling events"""
    limit = request.args.get('limit', 10, type=int)
    return jsonify({"events": events_buffer[-limit:]})


@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({"status": "healthy", "events_count": len(events_buffer)})


if __name__ == '__main__':
    print("🎯 Event Processor Starting...")
    print("📡 Listening for eKuiper events on port 8000")
    app.run(host='0.0.0.0', port=8000, debug=True)
