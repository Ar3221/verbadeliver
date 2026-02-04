# background_tasks.py
import threading
import time
from datetime import datetime, timedelta
from database import SessionLocal
from models import WeatherData, Order, User
from weather_service import WeatherService

class BackgroundWeatherUpdater:
    def __init__(self, weather_service, update_interval=1800):  # 30 minutes
        self.weather_service = weather_service
        self.update_interval = update_interval
        self.running = False
    
    def start(self):
        """Start background weather updates"""
        self.running = True
        thread = threading.Thread(target=self._update_loop)
        thread.daemon = True
        thread.start()
        print("🌤️ Background weather updater started")
    
    def stop(self):
        """Stop background weather updates"""
        self.running = False
    
    def _update_loop(self):
        """Main update loop"""
        while self.running:
            try:
                self._update_active_locations()
                time.sleep(self.update_interval)
            except Exception as e:
                print(f"❌ Background weather update error: {e}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    def _update_active_locations(self):
        """Update weather for active locations"""
        db = SessionLocal()
        try:
            # Get locations that need weather updates
            cutoff_time = datetime.utcnow() - timedelta(hours=1)
            
            # Update weather for pending/active orders
            active_orders = db.query(Order).filter(
                Order.status.in_(['pending', 'assigned', 'picked_up'])
            ).all()
            
            updated_cities = set()
            for order in active_orders:
                if order.delivery_city not in updated_cities:
                    self._update_city_weather(order.delivery_city)
                    updated_cities.add(order.delivery_city)
            
            # Update weather for recently active users
            active_users = db.query(User).filter(
                User.current_city.isnot(None),
                User.last_location_update > cutoff_time
            ).all()
            
            for user in active_users:
                if user.current_city not in updated_cities:
                    self._update_city_weather(user.current_city)
                    updated_cities.add(user.current_city)
            
            print(f"🌤️ Updated weather for {len(updated_cities)} locations")
            
        finally:
            db.close()
    
    def _update_city_weather(self, city):
        """Update weather for a specific city"""
        try:
            weather_data = self.weather_service.get_weather_by_city(city)
            if weather_data:
                self.weather_service.store_weather_data(city, weather_data)
        except Exception as e:
            print(f"❌ Error updating weather for {city}: {e}")

# Add to your app.py
weather_updater = BackgroundWeatherUpdater(weather_service)

if __name__ == '__main__':
    init_db()
    weather_updater.start()  # Start background weather updates
    app.run(debug=True)
