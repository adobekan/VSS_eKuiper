#!/usr/bin/env python3
"""
Event Subscriber for eKuiper charging recommendations
Subscribes to charging events and displays recommendations
"""

import json
import requests
import time
from datetime import datetime
from typing import Dict, Any


class ChargingEventSubscriber:
    def __init__(self, ekuiper_url: str = "http://localhost:9081"):
        self.ekuiper_url = ekuiper_url
        self.events_endpoint = f"{ekuiper_url}/streams/charging_events/events"
        
    def process_event(self, event: Dict[str, Any]):
        """Process and display a charging recommendation event"""
        print("\n" + "=" * 80)
        print(f"🔋 CHARGING RECOMMENDATION RECEIVED")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        
        # Extract event data
        current_soc = event.get('current_soc', 0)
        estimated_arrival_soc = event.get('estimated_arrival_soc', 0)
        distance_to_dest = event.get('distance_to_destination', 0)
        current_speed = event.get('speed', 0)
        estimated_range = event.get('estimated_range', 0)
        
        print(f"📍 Current Status:")
        print(f"   • State of Charge: {current_soc:.1f}%")
        print(f"   • Estimated Range: {estimated_range:.1f} km")
        print(f"   • Current Speed: {current_speed:.1f} km/h")
        print(f"   • Distance to Destination: {distance_to_dest:.1f} km")
        
        print(f"\n⚠️  Predicted Arrival SoC: {estimated_arrival_soc:.1f}%")
        
        if estimated_arrival_soc < 10:
            print("   🚨 CRITICAL: You will NOT make it to destination!")
        elif estimated_arrival_soc < 20:
            print("   ⚠️  WARNING: Very low battery at arrival. Charging strongly recommended.")
        else:
            print("   ℹ️  Low battery expected. Consider charging.")
        
        # Charging recommendations
        print(f"\n💡 Recommendations:")
        
        # Calculate needed charge
        target_soc = 80
        charge_needed = max(0, target_soc - current_soc)
        
        if charge_needed > 0:
            fast_charge_time = charge_needed / 2  # Assume 2%/min for fast charging
            normal_charge_time = charge_needed / 0.5  # Assume 0.5%/min for normal charging
            
            print(f"   • Charge to {target_soc}% (need +{charge_needed:.1f}%)")
            print(f"   • Fast Charging: ~{fast_charge_time:.0f} minutes")
            print(f"   • Normal Charging: ~{normal_charge_time:.0f} minutes")
        
        # Nearby charging stations (mock data)
        print(f"\n🔌 Nearby Charging Stations:")
        charging_stations = [
            {"name": "Tesla Supercharger - Downtown", "distance": 2.3, "type": "Fast", "available": 8},
            {"name": "ChargePoint Station", "distance": 3.7, "type": "Normal", "available": 4},
            {"name": "EVgo Fast Charging", "distance": 5.1, "type": "Fast", "available": 12}
        ]
        
        for i, station in enumerate(charging_stations, 1):
            print(f"   {i}. {station['name']}")
            print(f"      📏 {station['distance']} km away | ⚡ {station['type']} | "
                  f"🅿️  {station['available']} spots available")
        
        # Restaurant recommendations near charging stations
        print(f"\n🍽️  Restaurants Near Charging Stations:")
        restaurants = [
            {"name": "The Blue Café", "cuisine": "Italian", "distance": 0.2, "rating": 4.5, "station": 1},
            {"name": "Green Garden", "cuisine": "Vegan", "distance": 0.1, "rating": 4.7, "station": 1},
            {"name": "Burger Hub", "cuisine": "American", "distance": 0.3, "rating": 4.2, "station": 2},
            {"name": "Sushi Palace", "cuisine": "Japanese", "distance": 0.4, "rating": 4.8, "station": 3}
        ]
        
        for restaurant in restaurants:
            print(f"   • {restaurant['name']} ({restaurant['cuisine']})")
            print(f"     ⭐ {restaurant['rating']}/5 | 📏 {restaurant['distance']} km from Station #{restaurant['station']}")
        
        # Speed recommendations
        if current_speed > 100:
            reduction = current_speed - 90
            savings = reduction * 0.5  # Rough estimate
            print(f"\n🚗 Speed Optimization:")
            print(f"   • Current speed ({current_speed:.0f} km/h) increases consumption")
            print(f"   • Reducing to 90 km/h could save ~{savings:.1f}% battery")
            print(f"   • Estimated arrival SoC would improve to ~{estimated_arrival_soc + savings:.1f}%")
        
        print("=" * 80 + "\n")
    
    def subscribe(self, poll_interval: int = 5):
        """Subscribe to charging events (polling mode)"""
        print(f"🎧 Starting Event Subscriber")
        print(f"🔗 Connected to: {self.ekuiper_url}")
        print(f"⏱️  Polling every {poll_interval} seconds")
        print(f"⏳ Waiting for charging recommendation events...")
        print("=" * 80 + "\n")
        
        last_event_id = None
        
        while True:
            try:
                # In real scenario, this would be a proper subscription
                # For this demo, we'll simulate by checking the rule results
                time.sleep(poll_interval)
                
                # For demo: You would typically subscribe via MQTT or REST sink
                # This is a placeholder that would connect to eKuiper's output
                
            except KeyboardInterrupt:
                print("\n\n👋 Subscriber stopped by user")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                time.sleep(poll_interval)
    
    def mock_demo(self):
        """Run a mock demo with sample events"""
        print(f"🎬 Running Mock Demo Mode")
        print(f"   (In production, this would subscribe to actual eKuiper events)\n")
        
        # Sample events for demonstration
        sample_events = [
            {
                "current_soc": 45.2,
                "estimated_arrival_soc": 15.8,
                "distance_to_destination": 67.3,
                "speed": 95.5,
                "estimated_range": 98.4
            },
            {
                "current_soc": 28.5,
                "estimated_arrival_soc": 8.2,
                "distance_to_destination": 45.1,
                "speed": 110.0,
                "estimated_range": 52.3
            }
        ]
        
        for i, event in enumerate(sample_events, 1):
            print(f"\n[Mock Event {i}]")
            self.process_event(event)
            if i < len(sample_events):
                print("Waiting for next event...\n")
                time.sleep(3)


if __name__ == "__main__":
    import sys
    
    subscriber = ChargingEventSubscriber()
    
    # Check if demo mode
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        subscriber.mock_demo()
    else:
        subscriber.subscribe()
