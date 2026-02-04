# add_15_vehicles.py
from database import SessionLocal
from models import Vehicle, User
from datetime import datetime

def add_15_dummy_vehicles():
    """Add 15 diverse vehicles to the database for testing"""
    db = SessionLocal()
    try:
        print("🚗 Adding 15 dummy vehicles to database...")
        
        # First, get some driver users (or create them if they don't exist)
        drivers_data = [
            {'email': 'drone.pilot1@delivery.com', 'name': 'Drone Pilot Alpha'},
            {'email': 'drone.pilot2@delivery.com', 'name': 'Drone Pilot Beta'},
            {'email': 'bike.rider1@delivery.com', 'name': 'Bike Rider Kumar'},
            {'email': 'bike.rider2@delivery.com', 'name': 'Bike Rider Priya'},
            {'email': 'bike.rider3@delivery.com', 'name': 'Bike Rider Sam'},
            {'email': 'bike.rider4@delivery.com', 'name': 'Bike Rider Maya'},
            {'email': 'truck.driver1@delivery.com', 'name': 'Truck Driver Ravi'},
            {'email': 'truck.driver2@delivery.com', 'name': 'Truck Driver Meena'},
            {'email': 'truck.driver3@delivery.com', 'name': 'Truck Driver Arjun'},
            {'email': 'freelancer1@delivery.com', 'name': 'Freelancer Amit'},
            {'email': 'freelancer2@delivery.com', 'name': 'Freelancer Rita'},
            {'email': 'freelancer3@delivery.com', 'name': 'Freelancer Dev'}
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
        
        # 15 Diverse vehicles data
        vehicles_data = [
            # Drones (3 vehicles)
            {
                'type': 'drone',
                'capacity': 2.0,
                'battery_level': 95,
                'current_lat': 12.9716,
                'current_lng': 77.5946,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.50,
                'max_packages': 3,
                'weather_suitable': {'rain': False, 'snow': False, 'wind': True},
                'driver_name': 'Drone Pilot Alpha',
                'driver_id': driver_ids.get('Drone Pilot Alpha')
            },
            {
                'type': 'drone',
                'capacity': 1.5,
                'battery_level': 80,
                'current_lat': 12.9400,
                'current_lng': 77.5900,
                'status': 'charging',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.30,
                'max_packages': 2,
                'weather_suitable': {'rain': False, 'snow': False, 'wind': False},
                'driver_name': 'Drone Pilot Beta',
                'driver_id': driver_ids.get('Drone Pilot Beta')
            },
            {
                'type': 'drone',
                'capacity': 2.5,
                'battery_level': 65,
                'current_lat': 12.9730,
                'current_lng': 77.5960,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.70,
                'max_packages': 4,
                'weather_suitable': {'rain': False, 'snow': False, 'wind': True},
                'driver_name': 'Drone Pilot Gamma',
                'driver_id': None
            },
            
            # E-bikes (5 vehicles)
            {
                'type': 'e_bike',
                'capacity': 15.0,
                'battery_level': 92,
                'current_lat': 12.9800,
                'current_lng': 77.6000,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 2.00,
                'max_packages': 8,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Kumar',
                'driver_id': driver_ids.get('Bike Rider Kumar')
            },
            {
                'type': 'e_bike',
                'capacity': 12.0,
                'battery_level': 78,
                'current_lat': 12.9600,
                'current_lng': 77.5700,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.80,
                'max_packages': 6,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Priya',
                'driver_id': driver_ids.get('Bike Rider Priya')
            },
            {
                'type': 'e_bike',
                'capacity': 18.0,
                'battery_level': 85,
                'current_lat': 12.9820,
                'current_lng': 77.6020,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 2.20,
                'max_packages': 10,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Sam',
                'driver_id': driver_ids.get('Bike Rider Sam')
            },
            {
                'type': 'e_bike',
                'capacity': 10.0,
                'battery_level': 45,
                'current_lat': 12.9300,
                'current_lng': 77.6200,
                'status': 'charging',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.70,
                'max_packages': 5,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Maya',
                'driver_id': driver_ids.get('Bike Rider Maya')
            },
            {
                'type': 'e_bike',
                'capacity': 20.0,
                'battery_level': 90,
                'current_lat': 12.9850,
                'current_lng': 77.6150,
                'status': 'busy',
                'emissions_per_km': 0.0,
                'cost_per_km': 2.50,
                'max_packages': 12,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Charlie',
                'driver_id': None
            },
            
            # Electric Trucks (4 vehicles)
            {
                'type': 'electric_truck',
                'capacity': 500.0,
                'battery_level': 70,
                'current_lat': 12.9500,
                'current_lng': 77.5800,
                'status': 'available',
                'emissions_per_km': 0.2,
                'cost_per_km': 4.50,
                'max_packages': 50,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Ravi',
                'driver_id': driver_ids.get('Truck Driver Ravi')
            },
            {
                'type': 'electric_truck',
                'capacity': 300.0,
                'battery_level': 60,
                'current_lat': 12.9510,
                'current_lng': 77.5810,
                'status': 'maintenance',
                'emissions_per_km': 0.25,
                'cost_per_km': 4.00,
                'max_packages': 30,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Meena',
                'driver_id': driver_ids.get('Truck Driver Meena')
            },
            {
                'type': 'electric_truck',
                'capacity': 750.0,
                'battery_level': 88,
                'current_lat': 12.9100,
                'current_lng': 77.5600,
                'status': 'available',
                'emissions_per_km': 0.15,
                'cost_per_km': 5.20,
                'max_packages': 75,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Arjun',
                'driver_id': driver_ids.get('Truck Driver Arjun')
            },
            {
                'type': 'electric_truck',
                'capacity': 400.0,
                'battery_level': 55,
                'current_lat': 12.9200,
                'current_lng': 77.5900,
                'status': 'charging',
                'emissions_per_km': 0.18,
                'cost_per_km': 4.20,
                'max_packages': 40,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Delta',
                'driver_id': None
            },
            
            # Crowdsourced Vehicles (3 vehicles)
            {
                'type': 'crowdsourced',
                'capacity': 25.0,
                'battery_level': None,
                'current_lat': 12.9900,
                'current_lng': 77.6100,
                'status': 'available',
                'emissions_per_km': 1.2,
                'cost_per_km': 3.00,
                'max_packages': 15,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Freelancer Amit',
                'driver_id': driver_ids.get('Freelancer Amit')
            },
            {
                'type': 'crowdsourced',
                'capacity': 30.0,
                'battery_level': None,
                'current_lat': 12.9910,
                'current_lng': 77.6110,
                'status': 'busy',
                'emissions_per_km': 1.1,
                'cost_per_km': 2.80,
                'max_packages': 18,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Freelancer Rita',
                'driver_id': driver_ids.get('Freelancer Rita')
            },
            {
                'type': 'crowdsourced',
                'capacity': 35.0,
                'battery_level': None,
                'current_lat': 12.9950,
                'current_lng': 77.6050,
                'status': 'available',
                'emissions_per_km': 1.0,
                'cost_per_km': 3.20,
                'max_packages': 20,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Freelancer Dev',
                'driver_id': driver_ids.get('Freelancer Dev')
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
        status_counts = {'available': 0, 'busy': 0, 'charging': 0, 'maintenance': 0}
        
        for vehicle in vehicles:
            # Count by type
            if vehicle.type not in vehicle_types:
                vehicle_types[vehicle.type] = {'total': 0, 'available': 0, 'busy': 0, 'charging': 0, 'maintenance': 0}
            
            vehicle_types[vehicle.type]['total'] += 1
            vehicle_types[vehicle.type][vehicle.status] += 1
            
            # Count by status
            status_counts[vehicle.status] += 1
        
        print(f"\n🎯 Total Fleet Size: {len(vehicles)} vehicles")
        print(f"📈 Status Distribution:")
        for status, count in status_counts.items():
            print(f"  {status.title()}: {count}")
        
        print(f"\n🚗 Vehicle Type Breakdown:")
        for vehicle_type, stats in vehicle_types.items():
            print(f"\n{vehicle_type.upper().replace('_', ' ')}:")
            print(f"  Total: {stats['total']}")
            print(f"  Available: {stats['available']}")
            print(f"  Busy: {stats['busy']}")
            print(f"  Charging: {stats['charging']}")
            print(f"  Maintenance: {stats['maintenance']}")
        
    except Exception as e:
        print(f"❌ Error adding dummy vehicles: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_15_dummy_vehicles()
# add_15_vehicles.py
from database import SessionLocal
from models import Vehicle, User
from datetime import datetime

def add_15_dummy_vehicles():
    """Add 15 diverse vehicles to the database for testing"""
    db = SessionLocal()
    try:
        print("🚗 Adding 15 dummy vehicles to database...")
        
        # First, get some driver users (or create them if they don't exist)
        drivers_data = [
            {'email': 'drone.pilot1@delivery.com', 'name': 'Drone Pilot Alpha'},
            {'email': 'drone.pilot2@delivery.com', 'name': 'Drone Pilot Beta'},
            {'email': 'bike.rider1@delivery.com', 'name': 'Bike Rider Kumar'},
            {'email': 'bike.rider2@delivery.com', 'name': 'Bike Rider Priya'},
            {'email': 'bike.rider3@delivery.com', 'name': 'Bike Rider Sam'},
            {'email': 'bike.rider4@delivery.com', 'name': 'Bike Rider Maya'},
            {'email': 'truck.driver1@delivery.com', 'name': 'Truck Driver Ravi'},
            {'email': 'truck.driver2@delivery.com', 'name': 'Truck Driver Meena'},
            {'email': 'truck.driver3@delivery.com', 'name': 'Truck Driver Arjun'},
            {'email': 'freelancer1@delivery.com', 'name': 'Freelancer Amit'},
            {'email': 'freelancer2@delivery.com', 'name': 'Freelancer Rita'},
            {'email': 'freelancer3@delivery.com', 'name': 'Freelancer Dev'}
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
        
        # 15 Diverse vehicles data
        vehicles_data = [
            # Drones (3 vehicles)
            {
                'type': 'drone',
                'capacity': 2.0,
                'battery_level': 95,
                'current_lat': 12.9716,
                'current_lng': 77.5946,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.50,
                'max_packages': 3,
                'weather_suitable': {'rain': False, 'snow': False, 'wind': True},
                'driver_name': 'Drone Pilot Alpha',
                'driver_id': driver_ids.get('Drone Pilot Alpha')
            },
            {
                'type': 'drone',
                'capacity': 1.5,
                'battery_level': 80,
                'current_lat': 12.9400,
                'current_lng': 77.5900,
                'status': 'charging',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.30,
                'max_packages': 2,
                'weather_suitable': {'rain': False, 'snow': False, 'wind': False},
                'driver_name': 'Drone Pilot Beta',
                'driver_id': driver_ids.get('Drone Pilot Beta')
            },
            {
                'type': 'drone',
                'capacity': 2.5,
                'battery_level': 65,
                'current_lat': 12.9730,
                'current_lng': 77.5960,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.70,
                'max_packages': 4,
                'weather_suitable': {'rain': False, 'snow': False, 'wind': True},
                'driver_name': 'Drone Pilot Gamma',
                'driver_id': None
            },
            
            # E-bikes (5 vehicles)
            {
                'type': 'e_bike',
                'capacity': 15.0,
                'battery_level': 92,
                'current_lat': 12.9800,
                'current_lng': 77.6000,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 2.00,
                'max_packages': 8,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Kumar',
                'driver_id': driver_ids.get('Bike Rider Kumar')
            },
            {
                'type': 'e_bike',
                'capacity': 12.0,
                'battery_level': 78,
                'current_lat': 12.9600,
                'current_lng': 77.5700,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.80,
                'max_packages': 6,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Priya',
                'driver_id': driver_ids.get('Bike Rider Priya')
            },
            {
                'type': 'e_bike',
                'capacity': 18.0,
                'battery_level': 85,
                'current_lat': 12.9820,
                'current_lng': 77.6020,
                'status': 'available',
                'emissions_per_km': 0.0,
                'cost_per_km': 2.20,
                'max_packages': 10,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Sam',
                'driver_id': driver_ids.get('Bike Rider Sam')
            },
            {
                'type': 'e_bike',
                'capacity': 10.0,
                'battery_level': 45,
                'current_lat': 12.9300,
                'current_lng': 77.6200,
                'status': 'charging',
                'emissions_per_km': 0.0,
                'cost_per_km': 1.70,
                'max_packages': 5,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Maya',
                'driver_id': driver_ids.get('Bike Rider Maya')
            },
            {
                'type': 'e_bike',
                'capacity': 20.0,
                'battery_level': 90,
                'current_lat': 12.9850,
                'current_lng': 77.6150,
                'status': 'busy',
                'emissions_per_km': 0.0,
                'cost_per_km': 2.50,
                'max_packages': 12,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Bike Rider Charlie',
                'driver_id': None
            },
            
            # Electric Trucks (4 vehicles)
            {
                'type': 'electric_truck',
                'capacity': 500.0,
                'battery_level': 70,
                'current_lat': 12.9500,
                'current_lng': 77.5800,
                'status': 'available',
                'emissions_per_km': 0.2,
                'cost_per_km': 4.50,
                'max_packages': 50,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Ravi',
                'driver_id': driver_ids.get('Truck Driver Ravi')
            },
            {
                'type': 'electric_truck',
                'capacity': 300.0,
                'battery_level': 60,
                'current_lat': 12.9510,
                'current_lng': 77.5810,
                'status': 'maintenance',
                'emissions_per_km': 0.25,
                'cost_per_km': 4.00,
                'max_packages': 30,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Meena',
                'driver_id': driver_ids.get('Truck Driver Meena')
            },
            {
                'type': 'electric_truck',
                'capacity': 750.0,
                'battery_level': 88,
                'current_lat': 12.9100,
                'current_lng': 77.5600,
                'status': 'available',
                'emissions_per_km': 0.15,
                'cost_per_km': 5.20,
                'max_packages': 75,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Arjun',
                'driver_id': driver_ids.get('Truck Driver Arjun')
            },
            {
                'type': 'electric_truck',
                'capacity': 400.0,
                'battery_level': 55,
                'current_lat': 12.9200,
                'current_lng': 77.5900,
                'status': 'charging',
                'emissions_per_km': 0.18,
                'cost_per_km': 4.20,
                'max_packages': 40,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Truck Driver Delta',
                'driver_id': None
            },
            
            # Crowdsourced Vehicles (3 vehicles)
            {
                'type': 'crowdsourced',
                'capacity': 25.0,
                'battery_level': None,
                'current_lat': 12.9900,
                'current_lng': 77.6100,
                'status': 'available',
                'emissions_per_km': 1.2,
                'cost_per_km': 3.00,
                'max_packages': 15,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Freelancer Amit',
                'driver_id': driver_ids.get('Freelancer Amit')
            },
            {
                'type': 'crowdsourced',
                'capacity': 30.0,
                'battery_level': None,
                'current_lat': 12.9910,
                'current_lng': 77.6110,
                'status': 'busy',
                'emissions_per_km': 1.1,
                'cost_per_km': 2.80,
                'max_packages': 18,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Freelancer Rita',
                'driver_id': driver_ids.get('Freelancer Rita')
            },
            {
                'type': 'crowdsourced',
                'capacity': 35.0,
                'battery_level': None,
                'current_lat': 12.9950,
                'current_lng': 77.6050,
                'status': 'available',
                'emissions_per_km': 1.0,
                'cost_per_km': 3.20,
                'max_packages': 20,
                'weather_suitable': {'rain': True, 'snow': True, 'wind': True},
                'driver_name': 'Freelancer Dev',
                'driver_id': driver_ids.get('Freelancer Dev')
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
        status_counts = {'available': 0, 'busy': 0, 'charging': 0, 'maintenance': 0}
        
        for vehicle in vehicles:
            # Count by type
            if vehicle.type not in vehicle_types:
                vehicle_types[vehicle.type] = {'total': 0, 'available': 0, 'busy': 0, 'charging': 0, 'maintenance': 0}
            
            vehicle_types[vehicle.type]['total'] += 1
            vehicle_types[vehicle.type][vehicle.status] += 1
            
            # Count by status
            status_counts[vehicle.status] += 1
        
        print(f"\n🎯 Total Fleet Size: {len(vehicles)} vehicles")
        print(f"📈 Status Distribution:")
        for status, count in status_counts.items():
            print(f"  {status.title()}: {count}")
        
        print(f"\n🚗 Vehicle Type Breakdown:")
        for vehicle_type, stats in vehicle_types.items():
            print(f"\n{vehicle_type.upper().replace('_', ' ')}:")
            print(f"  Total: {stats['total']}")
            print(f"  Available: {stats['available']}")
            print(f"  Busy: {stats['busy']}")
            print(f"  Charging: {stats['charging']}")
            print(f"  Maintenance: {stats['maintenance']}")
        
    except Exception as e:
        print(f"❌ Error adding dummy vehicles: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_15_dummy_vehicles()
