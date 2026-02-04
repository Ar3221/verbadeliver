# Enhanced seed_vehicle.py
from database import SessionLocal, Base, engine
from models import Vehicle
from datetime import datetime

def get_db_session():
    return SessionLocal()

def create_tables():
    """Create all database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def check_vehicle_setup():
    """Check if vehicles exist, if not create sample vehicles"""
    # First, ensure tables exist
    if not create_tables():
        return
    
    db = get_db_session()
    try:
        vehicles = db.query(Vehicle).all()
        print(f"Total vehicles in database: {len(vehicles)}")
        
        if len(vehicles) == 0:
            print("No vehicles found. Creating sample vehicles...")
            create_sample_vehicles()
            # Check again after creation
            vehicles = db.query(Vehicle).all()
            print(f"Created {len(vehicles)} sample vehicles")
        
        for vehicle in vehicles:
            print(f"- {vehicle.type}: {vehicle.driver_name} (Status: {vehicle.status}, Capacity: {vehicle.capacity}kg)")
            
    except Exception as e:
        print(f"Error checking vehicle setup: {e}")
    finally:
        db.close()

def create_sample_vehicles():
    """Create sample vehicles for testing the delivery system"""
    # Ensure tables exist first
    create_tables()
    
    db = get_db_session()
    try:
        sample_vehicles = [
            Vehicle(
                type='drone',
                capacity=2.0,
                battery_level=85,
                current_lat=12.9716,
                current_lng=77.5946,
                status='available',
                emissions_per_km=0.0,
                cost_per_km=1.50,
                max_packages=3,
                weather_suitable={'rain': False, 'snow': False, 'wind': True},
                driver_name='Drone Operator Alpha'
            ),
            Vehicle(
                type='e_bike',
                capacity=15.0,
                battery_level=92,
                current_lat=12.9800,
                current_lng=77.6000,
                status='available',
                emissions_per_km=0.0,
                cost_per_km=2.00,
                max_packages=8,
                weather_suitable={'rain': True, 'snow': True, 'wind': True},
                driver_name='Bike Rider Kumar'
            ),
            Vehicle(
                type='e_bike',
                capacity=15.0,
                battery_level=78,
                current_lat=12.9600,
                current_lng=77.5700,
                status='available',
                emissions_per_km=0.0,
                cost_per_km=2.00,
                max_packages=8,
                weather_suitable={'rain': True, 'snow': True, 'wind': True},
                driver_name='Bike Rider Priya'
            ),
            Vehicle(
                type='electric_truck',
                capacity=500.0,
                battery_level=68,
                current_lat=12.9500,
                current_lng=77.5800,
                status='available',
                emissions_per_km=0.2,
                cost_per_km=4.50,
                max_packages=50,
                weather_suitable={'rain': True, 'snow': True, 'wind': True},
                driver_name='Truck Driver Ravi'
            ),
            Vehicle(
                type='crowdsourced',
                capacity=25.0,
                battery_level=None,
                current_lat=12.9900,
                current_lng=77.6100,
                status='available',
                emissions_per_km=1.2,
                cost_per_km=3.00,
                max_packages=15,
                weather_suitable={'rain': True, 'snow': True, 'wind': True},
                driver_name='Freelancer Amit'
            ),
            Vehicle(
                type='drone',
                capacity=1.5,
                battery_level=95,
                current_lat=12.9400,
                current_lng=77.5900,
                status='charging',
                emissions_per_km=0.0,
                cost_per_km=1.20,
                max_packages=2,
                weather_suitable={'rain': False, 'snow': False, 'wind': False},
                driver_name='Drone Operator Beta'
            )
        ]
        
        for vehicle in sample_vehicles:
            db.add(vehicle)
        
        db.commit()
        print(f"✅ Successfully created {len(sample_vehicles)} sample vehicles")
        
    except Exception as e:
        print(f"❌ Error creating sample vehicles: {e}")
        db.rollback()
    finally:
        db.close()

def show_vehicle_stats():
    """Display detailed vehicle statistics"""
    # Ensure tables exist first
    if not create_tables():
        return
        
    db = get_db_session()
    try:
        vehicles = db.query(Vehicle).all()
        
        if not vehicles:
            print("No vehicles found in database")
            return
        
        # Group by type
        vehicle_types = {}
        for vehicle in vehicles:
            if vehicle.type not in vehicle_types:
                vehicle_types[vehicle.type] = []
            vehicle_types[vehicle.type].append(vehicle)
        
        print(f"\n📊 Vehicle Fleet Statistics:")
        print(f"Total Vehicles: {len(vehicles)}")
        print("-" * 50)
        
        for vehicle_type, type_vehicles in vehicle_types.items():
            available = len([v for v in type_vehicles if v.status == 'available'])
            busy = len([v for v in type_vehicles if v.status == 'busy'])
            charging = len([v for v in type_vehicles if v.status == 'charging'])
            
            print(f"\n{vehicle_type.upper().replace('_', ' ')}:")
            print(f"  Total: {len(type_vehicles)}")
            print(f"  Available: {available}")
            print(f"  Busy: {busy}")
            print(f"  Charging: {charging}")
            
            total_capacity = sum(v.capacity for v in type_vehicles)
            avg_emissions = sum(v.emissions_per_km for v in type_vehicles) / len(type_vehicles)
            
            print(f"  Total Capacity: {total_capacity}kg")
            print(f"  Avg Emissions: {avg_emissions:.2f}kg/km")
        
    except Exception as e:
        print(f"Error showing vehicle stats: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🚗 Vehicle Seeding System")
    print("=" * 30)
    
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "check":
            check_vehicle_setup()
        elif command == "create":
            create_sample_vehicles()
        elif command == "stats":
            show_vehicle_stats()
        else:
            print("Unknown command. Available commands: check, create, stats")
    else:
        # Default behavior
        check_vehicle_setup()
        show_vehicle_stats()
