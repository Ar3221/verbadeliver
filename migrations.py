# migrations.py
from sqlalchemy import text, inspect, Column, Integer, String, DateTime
from database import engine, SessionLocal, Base
from datetime import datetime
import shutil
import os

class SchemaVersion(Base):
    __tablename__ = "schema_versions"
    
    id = Column(Integer, primary_key=True)
    version = Column(String(20), nullable=False)
    description = Column(String(200))
    applied_at = Column(DateTime, default=datetime.utcnow)

class DatabaseMigrator:
    def __init__(self):
        self.db = SessionLocal()
        self.inspector = inspect(engine)
        self.current_version = "2.3"  # Updated to include driver-vehicle relationships
    
    def get_current_schema_version(self):
        """Get the current schema version"""
        try:
            Base.metadata.create_all(bind=engine)
            latest = self.db.query(SchemaVersion).order_by(SchemaVersion.id.desc()).first()
            return latest.version if latest else "0.0"
        except:
            return "0.0"
    
    def set_schema_version(self, version, description):
        """Set new schema version"""
        try:
            new_version = SchemaVersion(version=version, description=description)
            self.db.add(new_version)
            self.db.commit()
            print(f"✅ Schema updated to version {version}")
        except Exception as e:
            print(f"❌ Error updating schema version: {e}")
    
    def backup_database(self):
        """Create backup before migration"""
        try:
            db_file = "delivery_system.db"
            if os.path.exists(db_file):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_file = f"delivery_system_backup_{timestamp}.db"
                shutil.copy2(db_file, backup_file)
                print(f"✅ Database backed up to {backup_file}")
                return backup_file
            return None
        except Exception as e:
            print(f"⚠️ Backup failed: {e}")
            return None
    
    def get_current_tables(self):
        return self.inspector.get_table_names()
    
    def get_table_columns(self, table_name):
        try:
            return [col['name'] for col in self.inspector.get_columns(table_name)]
        except:
            return []
    
    def table_exists(self, table_name):
        return table_name in self.get_current_tables()
    
    def column_exists(self, table_name, column_name):
        return column_name in self.get_table_columns(table_name)
    
    def add_column_if_not_exists(self, table_name, column_name, column_type):
        """Add column if it doesn't exist"""
        if not self.column_exists(table_name, column_name):
            try:
                query = f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"
                self.db.execute(text(query))
                self.db.commit()
                print(f"✅ Added column {column_name} to {table_name}")
                return True
            except Exception as e:
                print(f"⚠️ Could not add column {column_name}: {e}")
                self.db.rollback()
                return False
        else:
            print(f"✅ Column {column_name} already exists in {table_name}")
            return True
    
    def migrate_to_v1_0(self):
        """Initial migration - create basic tables"""
        print("🔄 Running initial migration v1.0...")
        Base.metadata.create_all(bind=engine)
        print("✅ Initial tables created")
    
    def migrate_to_v2_0(self):
        """Enhanced order system with products"""
        print("🔄 Migrating to v2.0 - Enhanced order system...")
        Base.metadata.create_all(bind=engine)
        
        order_migrations = [
            ('delivery_city', 'VARCHAR(100)'),
            ('delivery_postal_code', 'VARCHAR(20)'),
            ('delivery_phone', 'VARCHAR(20)'),
            ('total_amount', 'FLOAT DEFAULT 0.0'),
            ('total_weight', 'FLOAT DEFAULT 0.0'),
            ('total_volume', 'FLOAT DEFAULT 0.0'),
            ('delivered_at', 'DATETIME'),
            ('weather_id', 'INTEGER'),
            ('estimated_delivery_time', 'INTEGER DEFAULT 60'),
            ('weather_delay_factor', 'FLOAT DEFAULT 1.0'),
            ('route_difficulty', 'VARCHAR(50) DEFAULT "Easy"')
        ]
        
        for column_name, column_type in order_migrations:
            self.add_column_if_not_exists('orders', column_name, column_type)
        
        self.update_existing_order_data()
        print("✅ Migration to v2.0 completed")
    
    def migrate_to_v2_1(self):
        """Add user location and weather tracking"""
        print("🔄 Migrating to v2.1 - Location and weather tracking...")
        Base.metadata.create_all(bind=engine)
        
        user_migrations = [
            ('current_city', 'VARCHAR(100)'),
            ('current_latitude', 'FLOAT'),
            ('current_longitude', 'FLOAT'),
            ('last_location_update', 'DATETIME'),
            ('weather_notifications', 'BOOLEAN DEFAULT TRUE'),
            ('location_sharing', 'BOOLEAN DEFAULT TRUE')
        ]
        
        for column_name, column_type in user_migrations:
            self.add_column_if_not_exists('users', column_name, column_type)
        
        print("✅ Migration to v2.1 completed")
    
    def migrate_to_v2_2(self):
        """Add vehicle assignment system to orders"""
        print("🔄 Migrating to v2.2 - Vehicle assignment system...")
        Base.metadata.create_all(bind=engine)
        
        vehicle_assignment_migrations = [
            ('assigned_vehicle_id', 'INTEGER'),
            ('assignment_score', 'FLOAT'),
            ('assignment_reason', 'TEXT')
        ]
        
        for column_name, column_type in vehicle_assignment_migrations:
            self.add_column_if_not_exists('orders', column_name, column_type)
        
        print("✅ Migration to v2.2 completed")
    
    def migrate_to_v2_3(self):
        """Add driver-vehicle relationships"""
        print("🔄 Migrating to v2.3 - Driver-vehicle relationships...")
        
        vehicle_driver_migrations = [
            ('driver_id', 'INTEGER')
        ]
        
        for column_name, column_type in vehicle_driver_migrations:
            self.add_column_if_not_exists('vehicles', column_name, column_type)
        
        print("✅ Migration to v2.3 completed")
    
    def update_existing_order_data(self):
        """Update existing orders with default values"""
        print("🔄 Updating existing order data...")
        
        try:
            if self.table_exists('orders'):
                update_queries = [
                    "UPDATE orders SET delivery_city = 'Unknown' WHERE delivery_city IS NULL",
                    "UPDATE orders SET delivery_postal_code = '00000' WHERE delivery_postal_code IS NULL",
                    "UPDATE orders SET delivery_phone = 'Not provided' WHERE delivery_phone IS NULL",
                    "UPDATE orders SET total_amount = 0.0 WHERE total_amount IS NULL",
                    "UPDATE orders SET total_weight = 0.0 WHERE total_weight IS NULL",
                    "UPDATE orders SET total_volume = 0.0 WHERE total_volume IS NULL",
                    "UPDATE orders SET estimated_delivery_time = 60 WHERE estimated_delivery_time IS NULL",
                    "UPDATE orders SET weather_delay_factor = 1.0 WHERE weather_delay_factor IS NULL",
                    "UPDATE orders SET route_difficulty = 'Easy' WHERE route_difficulty IS NULL"
                ]
                
                for query in update_queries:
                    try:
                        self.db.execute(text(query))
                        self.db.commit()
                    except Exception as e:
                        print(f"⚠️ Update query failed: {e}")
                        self.db.rollback()
            
            print("✅ Existing data updated successfully")
            
        except Exception as e:
            print(f"⚠️ Error updating existing data: {e}")
            self.db.rollback()
    
    def needs_migration(self):
        """Check if migration is needed"""
        current = self.get_current_schema_version()
        return current != self.current_version
    
    def migrate_database(self):
        """Run complete database migration"""
        print("🚀 Starting automatic database migration...")
        
        current_db_version = self.get_current_schema_version()
        print(f"📊 Current DB version: {current_db_version}")
        print(f"🎯 Target version: {self.current_version}")
        
        if not self.needs_migration():
            print("✅ Database is already up to date!")
            return True
        
        backup_file = self.backup_database()
        
        try:
            if current_db_version < "1.0":
                self.migrate_to_v1_0()
            
            if current_db_version < "2.0":
                self.migrate_to_v2_0()
            
            if current_db_version < "2.1":
                self.migrate_to_v2_1()
            
            if current_db_version < "2.2":
                self.migrate_to_v2_2()
            
            if current_db_version < "2.3":
                self.migrate_to_v2_3()
            
            Base.metadata.create_all(bind=engine)
            
            self.set_schema_version(self.current_version, "Driver-vehicle relationship system")
            
            print("✅ Database migration completed successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Migration failed: {e}")
            if backup_file:
                print(f"💾 Backup available at: {backup_file}")
            self.db.rollback()
            return False
        finally:
            self.db.close()

def run_migrations():
    """Run database migrations"""
    migrator = DatabaseMigrator()
    return migrator.migrate_database()

if __name__ == "__main__":
    run_migrations()
