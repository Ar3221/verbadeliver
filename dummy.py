# add_dummy_vehicles.py
from database import SessionLocal
from models import Vehicle, User
from datetime import datetime

def add_dummy_vehicles():
    """Add sample vehicles to the database for testing"""
    db = SessionLocal()
    try:
        print("🚗 Adding dummy vehicles to database...")
        
        # First, get some driver users (or create them if they don't exist)
        drivers_data = [
            {'email': 'drone.pilot@delivery.com', 'name': 'Drone Pilot Alpha'},
            {'email': 'bike.rider1@delivery.com', 'name': 'Bike Rider Kumar'},
            {'email': 'bike.rider2@delivery.com', 'name': 'Bike Rider Priya'},
            {'email': 'truck.driver@delivery.com', 'name': 'Truck Driver Ravi'},
            {'email': 'freelancer@delivery.com', 'name': 'Freelancer Amit'}
        ]
        
        # Get driver IDs
        driver_ids = {}
        for driver_data in drivers_data:
            driver = db.query(User).filter(User.email == driver_data['email']).first()
            if driver:
                driver_ids[driver_data['name']] = driver.id
            else:
                driver_ids[driver_data['name']] = None
        
        # Clear existing vehicles (optional)
        existing_count = db.query(Vehicle).count()
        if existing_count > 0:
            print(f"Found {existing_count} existing vehicles. Clearing them...")
            db.query(Vehicle).delete()
            db.commit()
        
        # Sample vehicles data
        vehicles_data = [
            {
                'type': 'drone',
                'capacity': 2.0,  # 2kg capacity
                'battery_level': 85,
                'current_lat': 12.9716,  # Bangalore coordinates
                'current_lng': 77.5946,
                'status': 'available',
                'emissions_per_km': 0.0,  # Zero emissions
                'cost_per_km': 1.50,
                'max_packages': 3,
                'weather_suitable': {'rain': False, 'snow': False, 'wind': True},
                'driver_name': 'Drone Pilot Alpha',
                'driver_id': driver_ids.get('Drone Pilot Alpha')
            },
            {
                'type': 'drone',
                'capacity': 1.5,  # Smaller drone
                'battery_level': 95,
                'current_lat': 12.9400,
                'current_lng': 77.5900,
                'status': 'charging',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.20,
                'max_packages': 2,
                'weather_suitable': {'rain': False, 'snow': False, 'wind': False},
                'driver_name': 'Drone Pilot Beta',
                'driver_id': None  # No specific driver assigned
            },
            {
                'type': 'e_bike',
                'capacity': 15.0,  # 15kg capacity
                'battery_level': 92,
                'current_lat': 12.9800,
                'current_lng': 77.6000,
                'status': 'available',
                'emissions_per_km': 0.0,  # Zero emissions
                'cost_per_km': 2.00,
                'max_packages': 8,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Kumar',
                'driver_id': driver_ids.get('Bike Rider Kumar')
            },
            {
                'type': 'e_bike',
                'capacity': 15.0,
                'battery_level': 78,
                'current_lat': 12.9600,
                'current_lng': 77.5700,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 2.00,
                'max_packages': 8,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Priya',
                'driver_id': driver_ids.get('Bike Rider Priya')
            },
            {
                'type': 'electric_truck',
                'capacity': 500.0,  # 500kg capacity
                'battery_level': 68,
                'current_lat': 12.9500,
                'current_lng': 77.5800,
                'status': 'available',
                'emissions_per_km': 0.2,  # Low emissions
                'cost_per_km': 4.50,
                'max_packages': 50,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Ravi',
                'driver_id': driver_ids.get('Truck Driver Ravi')
            },
            {
                'type': 'crowdsourced',
                'capacity': 25.0,  # 25kg capacity
                'battery_level': None,  # Not electric
                'current_lat': 12.9900,
                'current_lng': 77.6100,
                'status': 'available',
                'emissions_per_km': 1.2,  # Higher emissions
                'cost_per_km': 3.00,
                'max_packages': 15,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Freelancer Amit',
                'driver_id': driver_ids.get('Freelancer Amit')
            },
            {
                'type': 'e_bike',
                'capacity': 12.0,  # Smaller e-bike
                'battery_level': 45,  # Low battery
                'current_lat': 12.9300,
                'current_lng': 77.6200,
                'status': 'charging',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.80,
                'max_packages': 6,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Charlie',
                'driver_id': None
            },
            {
                'type': 'electric_truck',
                'capacity': 300.0,  # Medium truck
                'battery_level': 88,
                'current_lat': 12.9100,
                'current_lng': 77.5600,
                'status': 'maintenance',
                'emissions_per_km': 0.15,
                'cost_per_km': 3.80,
                'max_packages': 30,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Delta',
                'driver_id': None
            }
        ]
        
        # Add vehicles to database
        for vehicle_data in vehicles_data:
            new_vehicle = Vehicle(**vehicle_data)
            db.add(new_vehicle)
        
        db.commit()
        
        print(f"✅ Successfully added {len(vehicles_data)} dummy vehicles!")
        
        # Display summary
        print("\n📊 Vehicle Fleet Summary:")
        vehicles = db.query(Vehicle).all()
        
        vehicle_types = {}
        for vehicle in vehicles:
            if vehicle.type not in vehicle_types:
                vehicle_types[vehicle.type] = {'total': 0, 'available': 0, 'busy': 0, 'charging': 0, 'maintenance': 0}
            
            vehicle_types[vehicle.type]['total'] += 1
            vehicle_types[vehicle.type][vehicle.status] += 1
        
        for vehicle_type, stats in vehicle_types.items():
            print(f"\n{vehicle_type.upper().replace('_', ' ')}:")
            print(f"  Total: {stats['total']}")
            print(f"  Available: {stats['available']}")
            print(f"  Busy: {stats['busy']}")
            print(f"  Charging: {stats['charging']}")
            print(f"  Maintenance: {stats['maintenance']}")
        
        print(f"\n🎯 Total Fleet Size: {len(vehicles)} vehicles")
        
    except Exception as e:
        print(f"❌ Error adding dummy vehicles: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_dummy_vehicles()
