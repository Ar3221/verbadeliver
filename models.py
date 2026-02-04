from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, Text,JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
import json

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(120), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # 'customer', 'driver', 'admin'
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    current_city = Column(String(100))
    current_latitude = Column(Float)
    current_longitude = Column(Float)
    last_location_update = Column(DateTime)
    
    # Weather preferences
    weather_notifications = Column(Boolean, default=True)
    location_sharing = Column(Boolean, default=True)
    
    # Relationships
    customer_orders = relationship("Order", foreign_keys="Order.customer_id", back_populates="customer")
    driver_orders = relationship("Order", foreign_keys="Order.driver_id", back_populates="driver")

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    category = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    weight_per_unit = Column(Float, nullable=False)  # Weight in kg
    size_length = Column(Float, nullable=False)      # Length in cm
    size_width = Column(Float, nullable=False)       # Width in cm
    size_height = Column(Float, nullable=False)      # Height in cm
    stock_quantity = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    order_items = relationship("OrderItem", back_populates="product")

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    driver_id = Column(Integer, ForeignKey("users.id"))
    delivery_address = Column(String(500), nullable=False)
    delivery_city = Column(String(100), nullable=False)
    delivery_postal_code = Column(String(20), nullable=False)
    delivery_phone = Column(String(20), nullable=False)
    
    # Order totals
    total_amount = Column(Float, nullable=False)
    total_weight = Column(Float, nullable=False)  # Total weight in kg
    total_volume = Column(Float, nullable=False)  # Total volume in cubic cm
    
    status = Column(String(50), default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    assigned_at = Column(DateTime)
    delivered_at = Column(DateTime)
    
    # Relationships
    customer = relationship("User", foreign_keys=[customer_id], back_populates="customer_orders")
    driver = relationship("User", foreign_keys=[driver_id], back_populates="driver_orders")
    order_items = relationship("OrderItem", back_populates="order")

    weather_id = Column(Integer, ForeignKey("weather_data.id"))
    weather_at_order = relationship("WeatherData", backref="orders")
    
    # Delivery optimization factors
    estimated_delivery_time = Column(Integer)  # minutes
    weather_delay_factor = Column(Float)       # multiplier (1.0 = no delay)
    route_difficulty = Column(String(50))      # Easy, Medium, Hard

    assigned_vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    assignment_score = Column(Float)  # Algorithm confidence score
    assignment_reason = Column(Text)  # Why this vehicle was chosen
    
    # Relationships
    assigned_vehicle = relationship("Vehicle", back_populates="assigned_orders")

class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    total_weight = Column(Float, nullable=False)
    total_volume = Column(Float, nullable=False)
    
    # Relationships
    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")

class WeatherData(Base):
    __tablename__ = "weather_data"
    
    id = Column(Integer, primary_key=True, index=True)
    location = Column(String(200), nullable=False)  # City or coordinates
    latitude = Column(Float)
    longitude = Column(Float)
    
    # Weather conditions
    temperature = Column(Float)  # Celsius
    humidity = Column(Float)     # Percentage
    wind_speed = Column(Float)   # km/h
    wind_direction = Column(String(10))  # N, NE, E, etc.
    weather_condition = Column(String(100))  # Clear, Rain, Snow, etc.
    visibility = Column(Float)   # km
    pressure = Column(Float)     # hPa
    
    # Weather impact factors
    precipitation = Column(Float)  # mm
    weather_severity = Column(String(50))  # Low, Medium, High
    delivery_impact_score = Column(Float)  # 1-10 scale
    
    # Timestamps
    recorded_at = Column(DateTime, default=datetime.utcnow)
    api_source = Column(String(50))  # OpenWeatherMap, WeatherAPI, etc.


class UserLocation(Base):
    __tablename__ = "user_locations"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    city = Column(String(100))
    address = Column(String(500))
    location_type = Column(String(50))  # 'login', 'order', 'manual'
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", backref="location_history")


class Vehicle(Base):
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True)
    type = Column(String(50), nullable=False)  # drone, e_bike, electric_truck, crowdsourced
    capacity = Column(Float, nullable=False)  # kg
    battery_level = Column(Integer)  # 0-100%
    current_lat = Column(Float)
    current_lng = Column(Float)
    status = Column(String(20), default='available')  # available, busy, charging, maintenance
    emissions_per_km = Column(Float, default=0)
    cost_per_km = Column(Float)
    last_updated = Column(DateTime, default=datetime.utcnow)
    current_load_kg = Column(Float, default=0)
    max_packages = Column(Integer, default=10)
    current_packages = Column(Integer, default=0)
    weather_suitable = Column(JSON)  # {"rain": true, "snow": false, "wind": true}
    vehicle_features = Column(JSON, default={})
    last_maintenance = Column(DateTime)
    driver_name = Column(String(100))
    driver_id = Column(Integer, ForeignKey("users.id"))
    driver = relationship("User", backref="assigned_vehicle")
    
    # Relationships
    assigned_orders = relationship("Order", back_populates="assigned_vehicle")
