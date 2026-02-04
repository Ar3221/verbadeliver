# setup.py
import subprocess
import sys
import os
from datetime import datetime

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully!")
        if result.stdout.strip():
            print(f"   Output: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stderr:
            print(f"   Error: {e.stderr.strip()}")
        return False

def check_prerequisites():
    """Check if required tools are installed"""
    print("🔍 Checking prerequisites...")
    
    # Check Python
    try:
        result = subprocess.run([sys.executable, "--version"], capture_output=True, text=True)
        python_version = result.stdout.strip()
        print(f"✅ {python_version} found")
    except Exception as e:
        print(f"❌ Python check failed: {e}")
        return False
    
    # Check pip
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], capture_output=True, text=True)
        pip_version = result.stdout.strip().split()[1]
        print(f"✅ pip {pip_version} found")
    except Exception as e:
        print(f"❌ pip check failed: {e}")
        return False
    
    return True

def install_dependencies():
    """Install required Python packages"""
    print("📦 Installing dependencies...")
    
    # Check if requirements.txt exists
    if not os.path.exists("requirements.txt"):
        print("⚠️ requirements.txt not found. Installing essential packages manually...")
        essential_packages = [
            "Flask==2.3.3",
            "SQLAlchemy==2.0.21",
            "Werkzeug==2.3.7",
            "requests==2.31.0",
            "python-dateutil==2.8.2",
            "bcrypt==4.0.1",
            "numpy==1.24.3"
        ]
        
        for package in essential_packages:
            command = f"{sys.executable} -m pip install {package}"
            if not run_command(command, f"Installing {package}"):
                return False
    else:
        # Install from requirements.txt
        command = f"{sys.executable} -m pip install -r requirements.txt"
        if not run_command(command, "Installing packages from requirements.txt"):
            return False
    
    return True

def setup_database():
    """Complete database setup for new users"""
    print("\n🚀 Setting up Delivery System Database...")
    
    # Step 1: Run migrations to create database schema
    if not run_command(f"{sys.executable} migrations.py", "Database migration"):
        print("⚠️ Migration failed. Trying alternative table creation...")
        if not run_command(f"{sys.executable} create_tables.py", "Creating database tables"):
            return False
    
    # Step 2: Create dummy users and sample data
    if not run_command(f"{sys.executable} dummy.py", "Creating dummy users and data"):
        return False
    
    # Step 3: Add vehicle fleet
    if not run_command(f"{sys.executable} add_15_vehicles.py", "Adding vehicle fleet"):
        return False
    
    # Step 4: Add product catalog
    if os.path.exists("seed_products.py"):
        if not run_command(f"{sys.executable} seed_products.py", "Adding product catalog"):
            print("⚠️ Product seeding failed, but continuing...")
    
    return True

def verify_setup():
    """Verify that setup was successful"""
    print("\n🔍 Verifying setup...")
    
    # Check if database file exists
    if os.path.exists("delivery_system.db"):
        print("✅ Database file created successfully")
    else:
        print("❌ Database file not found")
        return False
    
    # Check vehicle count
    try:
        result = subprocess.run([sys.executable, "seed_vehicle.py", "stats"], 
                              capture_output=True, text=True, timeout=30)
        if "Total vehicles" in result.stdout:
            print("✅ Vehicle fleet verified")
        else:
            print("⚠️ Vehicle verification unclear")
    except Exception as e:
        print(f"⚠️ Vehicle verification failed: {e}")
    
    return True

def display_completion_info():
    """Display completion information and next steps"""
    print("\n" + "="*60)
    print("🎉 Database setup completed successfully!")
    print("="*60)
    
    print("\n📋 You can now login with:")
    print("👤 Admin: admin@delivery.com / admin123")
    print("🛒 Customer: customer1@test.com / test123") 
    print("🚚 Driver: drone.pilot@delivery.com / pilot123")
    
    print("\n🚀 To start the application:")
    print(f"   {sys.executable} app.py")
    
    print("\n🌐 Then open your browser to:")
    print("   http://localhost:5000")
    
    print("\n📊 To check vehicle fleet status:")
    print(f"   {sys.executable} seed_vehicle.py stats")
    
    print("\n🔧 If you encounter issues:")
    print("   - Delete delivery_system.db and run setup.py again")
    print("   - Check that all Python packages are installed")
    print("   - Ensure you have write permissions in this directory")
    
    print("\n💡 Project Features:")
    print("   ✅ Smart vehicle assignment (drone/bike/truck)")
    print("   ✅ Weather-based delivery optimization")
    print("   ✅ Interactive maps with OpenStreetMap")
    print("   ✅ Real-time order tracking")
    print("   ✅ Professional admin dashboard")
    print("   ✅ Customer and driver portals")

def cleanup_on_failure():
    """Clean up partial setup on failure"""
    print("\n🧹 Cleaning up partial setup...")
    
    if os.path.exists("delivery_system.db"):
        try:
            os.remove("delivery_system.db")
            print("✅ Removed partial database file")
        except Exception as e:
            print(f"⚠️ Could not remove database file: {e}")

def main():
    """Main setup function"""
    print("🚚 Smart Delivery System - Automated Setup")
    print("="*50)
    print(f"Setup started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Step 1: Check prerequisites
        if not check_prerequisites():
            print("❌ Prerequisites check failed. Please install Python and pip.")
            return False
        
        # Step 2: Install dependencies
        if not install_dependencies():
            print("❌ Dependency installation failed.")
            return False
        
        # Step 3: Setup database
        if not setup_database():
            print("❌ Database setup failed.")
            cleanup_on_failure()
            return False
        
        # Step 4: Verify setup
        if not verify_setup():
            print("❌ Setup verification failed.")
            return False
        
        # Step 5: Display completion info
        display_completion_info()
        return True
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Setup interrupted by user.")
        cleanup_on_failure()
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error during setup: {e}")
        cleanup_on_failure()
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print(f"\n🎯 Setup completed successfully at {datetime.now().strftime('%H:%M:%S')}")
        sys.exit(0)
    else:
        print(f"\n💥 Setup failed at {datetime.now().strftime('%H:%M:%S')}")
        print("Please check the error messages above and try again.")
        sys.exit(1)
