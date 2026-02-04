from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from database import engine, SessionLocal, Base
from models import User, Order, Product, OrderItem, Vehicle, WeatherData, UserLocation
from weather_service import WeatherService
from migrations import run_migrations
import os
from vehicle_assignment import VehicleAssignmentService 
import json
from seed_vehicle import check_vehicle_setup, create_sample_vehicles

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Create tables
Base.metadata.create_all(bind=engine)

# Initialize weather service
weather_service = WeatherService(api_key=os.getenv('WEATHER_API_KEY', 'YOUR_OPENWEATHERMAP_API_KEY'))
vehicle_assignment_service = VehicleAssignmentService()
def get_db_session():
    return SessionLocal()

def init_db():
    """Initialize database with automatic migrations"""
    print("🔄 Initializing database...")
    
    # Run migrations first - THIS PREVENTS DATABASE DELETION
    migration_success = run_migrations()
    
    if not migration_success:
        print("❌ Database migration failed!")
        return False
    
    # Then create admin user and sample data
    db = get_db_session()
    try:
        # Create admin user if doesn't exist
        admin = db.query(User).filter(User.email == 'admin@delivery.com').first()
        if not admin:
            admin_user = User(
                email='admin@delivery.com',
                password_hash=generate_password_hash('admin123'),
                role='admin'
            )
            db.add(admin_user)
            db.commit()
            print("✅ Admin user created successfully!")
        
        print("✅ Database initialization completed!")
        return True
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def init_vehicles():
    """Initialize vehicles if none exist"""
    db = get_db_session()
    try:
        vehicle_count = db.query(Vehicle).count()
        if vehicle_count == 0:
            print("🚗 No vehicles found, creating sample vehicles...")
            create_sample_vehicles()
        else:
            print(f"✅ Found {vehicle_count} vehicles in database")
    finally:
        db.close()


# Helper functions
def update_user_location(user_id, city, latitude, longitude, location_type):
    """Update user's current location and store location history"""
    db = get_db_session()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.current_city = city
            user.current_latitude = float(latitude) if latitude else None
            user.current_longitude = float(longitude) if longitude else None
            user.last_location_update = datetime.utcnow()
        
        location_record = UserLocation(
            user_id=user_id,
            city=city,
            latitude=float(latitude) if latitude else None,
            longitude=float(longitude) if longitude else None,
            location_type=location_type
        )
        db.add(location_record)
        db.commit()
        
        print(f"✅ Location updated for user {user_id}: {city}")
        
    except Exception as e:
        print(f"❌ Error updating location: {e}")
        db.rollback()
    finally:
        db.close()

def update_location_weather(city):
    """Fetch and store current weather for a location"""
    try:
        weather_data = weather_service.get_weather_by_city(city)
        if weather_data:
            weather_service.store_weather_data(city, weather_data)
            print(f"✅ Weather updated for {city}")
            return True
    except Exception as e:
        print(f"❌ Error updating weather for {city}: {e}")
        return False

# Main Routes
@app.route('/')
def home():
    return render_template('home.html')
@app.route('/place-order')
def place_order():
    """Redirect to products page for order placement"""
    if 'user_id' not in session or session['user_role'] != 'customer':
        return redirect(url_for('login'))
    
    return redirect(url_for('products'))

@app.route('/admin/seed-vehicles')
def seed_vehicles_route():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    try:
        from seed_vehicle import check_vehicle_setup
        check_vehicle_setup()
        flash('Vehicle setup completed successfully!')
    except Exception as e:
        flash(f'Error setting up vehicles: {str(e)}')
    
    return redirect(url_for('admin_vehicles'))

# Update your init function
def init_vehicles():
    """Initialize vehicles using the seeding system"""
    try:
        from seed_vehicle import check_vehicle_setup
        check_vehicle_setup()
    except Exception as e:
        print(f"Error initializing vehicles: {e}")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        # Optional: Get location from form (if user provides)
        user_city = request.form.get('city', '')
        user_latitude = request.form.get('latitude', '')
        user_longitude = request.form.get('longitude', '')
        
        db = get_db_session()
        try:
            user = db.query(User).filter(User.email == email).first()
            
            if user and check_password_hash(user.password_hash, password):
                session['user_id'] = user.id
                session['user_role'] = user.role
                session['user_email'] = user.email
                
                # Update user location if provided
                if user_city or (user_latitude and user_longitude):
                    update_user_location(user.id, user_city, user_latitude, user_longitude, 'login')
                
                # Fetch and store current weather for user's location
                if hasattr(user, 'current_city') and user.current_city:
                    update_location_weather(user.current_city)
                
                # Redirect based on role
                if user.role == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif user.role == 'driver':
                    return redirect(url_for('driver_dashboard'))
                else:
                    return redirect(url_for('customer_dashboard'))
            else:
                flash('Invalid email or password')
        finally:
            db.close()
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        
        db = get_db_session()
        try:
            existing_user = db.query(User).filter(User.email == email).first()
            if existing_user:
                flash('Email already registered')
                return render_template('register.html')
            
            new_user = User(
                email=email,
                password_hash=generate_password_hash(password),
                role=role
            )
            db.add(new_user)
            db.commit()
            
            flash('Registration successful! Please login.')
            return redirect(url_for('login'))
        finally:
            db.close()
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# Customer Routes
@app.route('/customer-dashboard')
def customer_dashboard():
    if 'user_id' not in session or session['user_role'] != 'customer':
        return redirect(url_for('login'))
    
    customer_id = session['user_id']
    db = get_db_session()
    try:
        # Get orders with vehicle information
        orders = db.query(Order).filter(Order.customer_id == customer_id).all()
        
        # Enhance orders with vehicle details
        for order in orders:
            if order.assigned_vehicle_id:
                order.vehicle = db.query(Vehicle).filter(Vehicle.id == order.assigned_vehicle_id).first()
        
        return render_template('customer_dashboard.html', orders=orders)
    finally:
        db.close()

@app.route('/admin/vehicle-assignments')
def vehicle_assignments():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        # Get all vehicles with their current assignments
        vehicles = db.query(Vehicle).all()
        
        # Get recent assignments
        recent_assignments = db.query(Order).filter(
            Order.assigned_vehicle_id.isnot(None)
        ).order_by(Order.assigned_at.desc()).limit(20).all()
        
        # Assignment statistics
        total_orders = db.query(Order).count()
        assigned_orders = db.query(Order).filter(Order.assigned_vehicle_id.isnot(None)).count()
        assignment_rate = (assigned_orders / total_orders * 100) if total_orders > 0 else 0
        
        return render_template('vehicle_assignments.html', 
                             vehicles=vehicles,
                             recent_assignments=recent_assignments,
                             assignment_rate=assignment_rate)
    finally:
        db.close()


@app.route('/products')
def products():
    if 'user_id' not in session or session['user_role'] != 'customer':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        products = db.query(Product).filter(Product.is_active == True).all()
        return render_template('products.html', products=products)
    finally:
        db.close()

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    if 'user_id' not in session or session['user_role'] != 'customer':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            flash('Product not found')
            return redirect(url_for('products'))
        return render_template('product_detail.html', product=product)
    finally:
        db.close()


@app.route('/admin/setup-vehicles')
def setup_vehicles():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        vehicle_count = db.query(Vehicle).count()
        
        if vehicle_count == 0:
            # Create sample vehicles
            create_sample_vehicles()
            flash('Sample vehicles created successfully!')
        else:
            flash(f'Database already has {vehicle_count} vehicles')
        
        return redirect(url_for('admin_vehicles'))
        
    finally:
        db.close()

@app.route('/admin/vehicles')
def admin_vehicles():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        vehicles = db.query(Vehicle).all()
        
        # Calculate statistics
        total_vehicles = len(vehicles)
        available_vehicles = len([v for v in vehicles if v.status == 'available'])
        busy_vehicles = len([v for v in vehicles if v.status == 'busy'])
        charging_vehicles = len([v for v in vehicles if v.status == 'charging'])
        
        stats = {
            'total': total_vehicles,
            'available': available_vehicles,
            'busy': busy_vehicles,
            'charging': charging_vehicles
        }
        
        return render_template('admin_vehicles.html', vehicles=vehicles, stats=stats)
    finally:
        db.close()

@app.route('/admin/vehicle-status/<int:vehicle_id>/<new_status>')
def update_vehicle_status(vehicle_id, new_status):
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
        if vehicle:
            vehicle.status = new_status
            vehicle.last_updated = datetime.utcnow()
            db.commit()
            flash(f'Vehicle {vehicle.driver_name} status updated to {new_status}')
        else:
            flash('Vehicle not found')
    finally:
        db.close()
    
    return redirect(url_for('admin_vehicles'))

@app.route('/add-to-cart', methods=['POST'])
def add_to_cart():
    if 'user_id' not in session or session['user_role'] != 'customer':
        return redirect(url_for('login'))

    # Collect form data
    product_id = request.form['product_id']
    quantity = int(request.form['quantity'])
    delivery_address = request.form['delivery_address']
    delivery_city = request.form['delivery_city']
    delivery_postal_code = request.form['delivery_postal_code']
    delivery_phone = request.form['delivery_phone']
    delivery_lat = float(request.form.get('delivery_lat', 12.9716))
    delivery_lng = float(request.form.get('delivery_lng', 77.5946))

    db = get_db_session()
    try:
        # Product validation
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            flash('Product not found')
            return redirect(url_for('products'))

        if product.stock_quantity < quantity:
            flash('Insufficient stock')
            return redirect(url_for('product_detail', product_id=product_id))

        # Calculate order totals
        total_price = product.price * quantity
        total_weight = product.weight_per_unit * quantity
        total_volume = (product.size_length * product.size_width * product.size_height) * quantity

        # (Optional) Update user location
        update_user_location(session['user_id'], delivery_city, delivery_lat, delivery_lng, 'order')

        # (Optional) Weather integration
        weather_info = None
        try:
            weather_data = weather_service.get_weather_by_city(delivery_city)
            weather_record = weather_service.store_weather_data(delivery_city, weather_data)
            if weather_record:
                weather_info = {
                    'id': weather_record.get('id') if isinstance(weather_record, dict) else weather_record.id,
                    'condition': weather_record.get('condition') if isinstance(weather_record, dict) else weather_record.weather_condition,
                    'temperature': weather_record.get('temperature') if isinstance(weather_record, dict) else weather_record.temperature,
                    'severity': weather_record.get('severity') if isinstance(weather_record, dict) else weather_record.weather_severity,
                    'impact_score': weather_record.get('impact_score') if isinstance(weather_record, dict) else weather_record.delivery_impact_score,
                    'scenario_name': weather_record.get('scenario_name', 'Default') if isinstance(weather_record, dict) else 'Default',
                    'suitable_vehicles': weather_record.get('suitable_vehicles', []) if isinstance(weather_record, dict) else []
                }
        except Exception as e:
            print(f"Weather integration error: {e}")
            weather_info = None

        # Calculate delivery estimates
        base_delivery_time = 60
        weather_delay_factor = 1.0
        if weather_info:
            weather_delay_factor = 1 + (weather_info['impact_score'] - 1) * 0.2
        estimated_delivery = int(base_delivery_time * weather_delay_factor)

        # Determine route difficulty
        route_difficulty = "Easy"
        if weather_info:
            if weather_info['impact_score'] > 7:
                route_difficulty = "Hard"
            elif weather_info['impact_score'] > 4:
                route_difficulty = "Medium"

        # Create order (status is pending, no vehicle assigned)
        new_order = Order(
            customer_id=session['user_id'],
            delivery_address=delivery_address,
            delivery_city=delivery_city,
            delivery_postal_code=delivery_postal_code,
            delivery_phone=delivery_phone,
            total_amount=total_price,
            total_weight=total_weight,
            total_volume=total_volume,
            weather_id=weather_info['id'] if weather_info else None,
            estimated_delivery_time=estimated_delivery,
            weather_delay_factor=weather_delay_factor,
            route_difficulty=route_difficulty,
            status='pending'  # Explicitly set to pending
        )
        db.add(new_order)
        db.flush()

        # Create order item
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=product.id,
            quantity=quantity,
            unit_price=product.price,
            total_price=total_price,
            total_weight=total_weight,
            total_volume=total_volume
        )
        db.add(order_item)

        # Update stock
        product.stock_quantity -= quantity
        db.commit()

        # Confirmation message
        weather_message = ""
        if weather_info:
            weather_message = f" Weather conditions: {weather_info['condition']}, {weather_info['temperature']}°C ({weather_info['severity']} impact)."
        assignment_message = " Order placed successfully and is pending admin assignment."
        success_message = f'Order placed successfully! Order ID: #{new_order.id}.{weather_message}{assignment_message}'
        flash(success_message)
        return redirect(url_for('customer_dashboard'))

    except Exception as e:
        db.rollback()
        flash(f'Error placing order: {str(e)}')
        return redirect(url_for('product_detail', product_id=product_id))
    finally:
        db.close()


@app.route('/admin/add-vehicle', methods=['GET', 'POST'])
def add_vehicle():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        db = get_db_session()
        try:
            weather_suitable = {
                'rain': 'rain' in request.form.getlist('weather_suitable'),
                'snow': 'snow' in request.form.getlist('weather_suitable'),
                'wind': 'wind' in request.form.getlist('weather_suitable')
            }
            
            new_vehicle = Vehicle(
                type=request.form['type'],
                capacity=float(request.form['capacity']),
                battery_level=int(request.form['battery_level']),
                current_lat=float(request.form['current_lat']),
                current_lng=float(request.form['current_lng']),
                emissions_per_km=float(request.form['emissions_per_km']),
                cost_per_km=float(request.form['cost_per_km']),
                max_packages=int(request.form['max_packages']),
                weather_suitable=weather_suitable,
                driver_name=request.form['driver_name']
            )
            db.add(new_vehicle)
            db.commit()
            flash('Vehicle added successfully!')
            return redirect(url_for('admin_vehicles'))
        finally:
            db.close()
    
    return render_template('add_vehicle.html')

@app.route('/admin/reassign-order/<int:order_id>')
def reassign_order(order_id):
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if order:
            # Get delivery coordinates (you might need to geocode the address)
            delivery_lat = 12.9716  # Default coordinates
            delivery_lng = 77.5946
            
            assignment_result = vehicle_assignment_service.assign_best_vehicle(
                order_id=order_id,
                delivery_lat=delivery_lat,
                delivery_lng=delivery_lng
            )
            
            if assignment_result:
                flash(f'Order reassigned to {assignment_result["vehicle"].type}!')
            else:
                flash('No suitable vehicle found for reassignment.')
    finally:
        db.close()
    
    return redirect(url_for('admin_dashboard'))



# Driver Routes
@app.route('/order-details/<int:order_id>')
def order_details_api(order_id):
    if 'user_id' not in session:
        return {'error': 'Unauthorized'}, 401
    
    db = get_db_session()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        
        if not order:
            return {'error': 'Order not found'}, 404
        
        # Check if user has permission to view this order
        if session['user_role'] == 'customer' and order.customer_id != session['user_id']:
            return {'error': 'Unauthorized'}, 401
        
        response_data = {
            'order_id': order.id,
            'items': [
                {
                    'name': item.product.name,
                    'quantity': item.quantity,
                    'weight': f"{item.total_weight:.2f}",
                    'price': f"{item.total_price:.2f}"
                }
                for item in order.order_items
            ],
            'vehicle': {
                'type': order.assigned_vehicle.type.replace('_', ' ').title() if order.assigned_vehicle else 'Not assigned',
                'driver_name': order.assigned_vehicle.driver_name if order.assigned_vehicle else 'Not assigned',
                'capacity': f"{order.assigned_vehicle.capacity:.1f}" if order.assigned_vehicle else 'N/A',
                'emissions': f"{order.assigned_vehicle.emissions_per_km:.2f}" if order.assigned_vehicle else 'N/A'
            },
            'delivery': {
                'address': order.delivery_address,
                'city': order.delivery_city,
                'postal_code': order.delivery_postal_code,
                'phone': order.delivery_phone
            },
            'timeline': {
                'created': order.created_at.strftime('%Y-%m-%d %H:%M'),
                'assigned': order.assigned_at.strftime('%Y-%m-%d %H:%M') if order.assigned_at else 'Not assigned',
                'estimated': f"{order.estimated_delivery_time} minutes" if order.estimated_delivery_time else 'TBD'
            }
        }
        
        # Add weather info if available
        if order.weather_at_order:
            response_data['weather'] = {
                'condition': order.weather_at_order.weather_condition,
                'temperature': order.weather_at_order.temperature,
                'severity': order.weather_at_order.weather_severity
            }
        
        return response_data
        
    finally:
        db.close()

@app.route('/driver-dashboard')
def driver_dashboard():
    if 'user_id' not in session or session['user_role'] != 'driver':
        return redirect(url_for('login'))
    
    driver_id = session['user_id']
    db = get_db_session()
    try:
        # Get driver's assigned vehicle
        vehicle = db.query(Vehicle).filter(Vehicle.driver_id == driver_id).first()
        
        # Get assigned orders
        assigned_orders = db.query(Order).filter(Order.driver_id == driver_id).all()
        
        # Get completed orders for today
        from datetime import date
        today = date.today()
        completed_orders = db.query(Order).filter(
            Order.driver_id == driver_id,
            Order.status == 'delivered',
            Order.delivered_at >= today
        ).all()
        
        return render_template('driver_dashboard.html', 
                             assigned_orders=assigned_orders,
                             completed_orders=completed_orders,
                             vehicle=vehicle)
    finally:
        db.close()

@app.route('/update-order-status', methods=['POST'])
def update_order_status():
    if 'user_id' not in session or session['user_role'] != 'driver':
        return redirect(url_for('login'))
    
    order_id = request.form['order_id']
    status = request.form['status']
    
    db = get_db_session()
    try:
        order = db.query(Order).filter(Order.id == order_id, Order.driver_id == session['user_id']).first()
        if order:
            order.status = status
            if status == 'delivered':
                order.delivered_at = datetime.utcnow()
            db.commit()
            flash(f'Order status updated to {status.replace("_", " ").title()}!')
    finally:
        db.close()
    
    return redirect(url_for('driver_dashboard'))

# Admin Routes
# Add these routes to your app.py

@app.route('/admin-dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        # Get all orders
        orders = db.query(Order).order_by(Order.created_at.desc()).all()
        
        # Get all vehicles
        vehicles = db.query(Vehicle).all()
        
        # Calculate vehicle statistics
        vehicle_stats = {
            'total': len(vehicles),
            'available': len([v for v in vehicles if v.status == 'available']),
            'busy': len([v for v in vehicles if v.status == 'busy']),
            'charging': len([v for v in vehicles if v.status == 'charging']),
            'maintenance': len([v for v in vehicles if v.status == 'maintenance'])
        }
        
        # Debug print to verify data
        print(f"Debug: Total vehicles found: {len(vehicles)}")
        print(f"Debug: Available vehicles: {vehicle_stats['available']}")
        
        return render_template('admin_dashboard.html', 
                             orders=orders, 
                             vehicles=vehicles,
                             vehicle_stats=vehicle_stats)
    except Exception as e:
        print(f"Error in admin dashboard: {e}")
        return render_template('admin_dashboard.html', 
                             orders=[], 
                             vehicles=[],
                             vehicle_stats={'total': 0, 'available': 0, 'busy': 0, 'charging': 0, 'maintenance': 0})
    finally:
        db.close()

@app.route('/assign-driver-vehicle', methods=['POST'])
def assign_driver_vehicle():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    try:
        order_id = request.form.get('order_id')
        vehicle_id = request.form.get('vehicle_id')
        delivery_notes = request.form.get('delivery_notes', '')
        
        if not order_id or not vehicle_id:
            flash('Error: Missing order ID or vehicle ID')
            return redirect(url_for('admin_dashboard'))
        
        db = get_db_session()
        try:
            order = db.query(Order).filter(Order.id == order_id).first()
            vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
            
            if not order:
                flash(f'Error: Order #{order_id} not found')
                return redirect(url_for('admin_dashboard'))
            
            if not vehicle:
                flash('Error: Selected vehicle not found')
                return redirect(url_for('admin_dashboard'))
            
            if vehicle.status != 'available':
                flash(f'Error: Vehicle {vehicle.driver_name} is not available')
                return redirect(url_for('admin_dashboard'))
            
            # Check if vehicle has sufficient capacity
            if vehicle.capacity < order.total_weight:
                flash(f'Error: Vehicle capacity ({vehicle.capacity}kg) insufficient for order weight ({order.total_weight}kg)')
                return redirect(url_for('admin_dashboard'))
            
            # Assign vehicle to order
            order.assigned_vehicle_id = vehicle.id
            order.driver_id = vehicle.driver_id
            order.status = 'assigned'
            order.assigned_at = datetime.utcnow()
            order.assignment_reason = f"Manually assigned by admin. {delivery_notes}" if delivery_notes else "Manually assigned by admin"
            
            # Update vehicle status
            vehicle.status = 'busy'
            vehicle.current_load_kg = (vehicle.current_load_kg or 0) + order.total_weight
            vehicle.current_packages = (vehicle.current_packages or 0) + len(order.order_items)
            
            db.commit()
            
            flash(f'✅ Order #{order_id} successfully assigned to {vehicle.driver_name}!')
            
        except Exception as e:
            db.rollback()
            flash(f'Database error during assignment: {str(e)}')
            print(f"Assignment error: {e}")  # For debugging
        finally:
            db.close()
            
    except Exception as e:
        flash(f'Error processing assignment: {str(e)}')
        print(f"Route error: {e}")  # For debugging
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/products')
def admin_products():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        products = db.query(Product).all()
        return render_template('admin_products.html', products=products)
    finally:
        db.close()

@app.route('/auto-assign-vehicle', methods=['POST'])
def auto_assign_vehicle():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return {'error': 'Unauthorized'}, 401
    
    order_id = request.form['order_id']
    
    db = get_db_session()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return {'success': False, 'error': 'Order not found'}
        
        # Get delivery coordinates
        delivery_lat = 12.9716  # Default coordinates for Bangalore
        delivery_lng = 77.5946
        
        # Run the assignment algorithm
        assignment_result = vehicle_assignment_service.assign_best_vehicle(
            order_id=order_id,
            delivery_lat=delivery_lat,
            delivery_lng=delivery_lng,
            weather_info=None
        )
        
        if assignment_result and assignment_result.get('assignment_successful'):
            # The vehicle status should already be updated in the assignment service
            # But let's ensure it's properly committed
            db.commit()
            
            vehicle_data = assignment_result['vehicle']
            score = assignment_result['score']
            quality = assignment_result.get('assignment_quality', 'Good')
            
            return {
                'success': True,
                'vehicle_type': vehicle_data['type'].replace('_', ' ').title(),
                'driver_name': vehicle_data['driver_name'],
                'score': f"{score:.1f}",
                'quality': quality,
                'message': 'Driver assigned successfully!'
            }
        else:
            error_msg = assignment_result.get('error', 'No suitable vehicle found') if assignment_result else 'Assignment service unavailable'
            return {
                'success': False,
                'error': error_msg
            }
            
    except Exception as e:
        db.rollback()
        print(f"Auto assignment error: {e}")
        return {
            'success': False,
            'error': f'Assignment failed: {str(e)}'
        }
    finally:
        db.close()

@app.route('/assignment-details/<int:order_id>')
def assignment_details(order_id):
    if 'user_id' not in session or session['user_role'] != 'admin':
        return {'error': 'Unauthorized'}, 401
    
    db = get_db_session()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order or not order.assigned_vehicle:
            return {'error': 'Order not found or not assigned'}, 404
        
        # Get all vehicles to show alternatives
        all_vehicles = db.query(Vehicle).all()
        
        # Simulate scoring for all vehicles to show alternatives
        alternatives = []
        for vehicle in all_vehicles:
            if vehicle.id != order.assigned_vehicle_id:
                # You can call your scoring function here for each vehicle
                alternatives.append({
                    'type': vehicle.type.replace('_', ' ').title(),
                    'driver': vehicle.driver_name,
                    'score': '65.0',  # You can calculate actual score
                    'reason': 'Lower score than selected vehicle'
                })
        
        response_data = {
            'order_id': order.id,
            'selected_vehicle': {
                'type': order.assigned_vehicle.type.replace('_', ' ').title(),
                'driver': order.assigned_vehicle.driver_name,
                'score': f"{order.assignment_score:.1f}" if order.assignment_score else 'N/A'
            },
            'scores': {
                'capacity': '25.0',
                'weather': '20.0',
                'emission': '18.5',
                'cost': '12.0',
                'distance': '8.5',
                'battery': '4.0',
                'availability': '5.0'
            },
            'weather': {
                'scenario': 'Perfect Conditions',
                'impact': '1.0',
                'suitable_vehicles': ['drone', 'e_bike', 'electric_truck', 'crowdsourced']
            },
            'alternatives': alternatives[:3]  # Show top 3 alternatives
        }
        
        return response_data
        
    finally:
        db.close()

@app.route('/admin/assign-vehicle/<int:order_id>', methods=['POST'])
def admin_assign_vehicle(order_id):
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    db = get_db_session()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            flash('Order not found')
            return redirect(url_for('admin_dashboard'))
        if order.status != 'pending':
            flash('Order is already assigned or cannot be assigned.')
            return redirect(url_for('admin_dashboard'))

        # You can use order's delivery_lat/lng if you store them, else use a default or geocode
        delivery_lat = getattr(order, 'delivery_latitude', 12.9716)
        delivery_lng = getattr(order, 'delivery_longitude', 77.5946)

        # Optionally, get weather_info if you want to use it
        weather_info = None
        if order.weather_id:
            weather_data = db.query(WeatherData).filter(WeatherData.id == order.weather_id).first()
            if weather_data:
                weather_info = {
                    'scenario_name': 'Default',
                    'impact_score': getattr(weather_data, 'delivery_impact_score', 1.0),
                    'suitable_vehicles': ['drone', 'e_bike', 'electric_truck', 'crowdsourced']
                }

        assignment_result = vehicle_assignment_service.assign_best_vehicle(
            order_id=order.id,
            delivery_lat=delivery_lat,
            delivery_lng=delivery_lng,
            weather_info=weather_info
        )
        if assignment_result and assignment_result.get('assignment_successful'):
            order.status = 'assigned'
            db.commit()
            flash('Driver assigned successfully!')
        else:
            flash('No suitable vehicle found for this order.')
    except Exception as e:
        db.rollback()
        flash(f'Error during assignment: {str(e)}')
    finally:
        db.close()
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/assignment-dashboard')
def assignment_dashboard():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        # Get assignment statistics
        total_vehicles = db.query(Vehicle).count()
        available_vehicles = db.query(Vehicle).filter(Vehicle.status == 'available').count()
        busy_vehicles = db.query(Vehicle).filter(Vehicle.status == 'busy').count()
        
        # Get recent assignments
        recent_assignments = db.query(Order).filter(
            Order.assigned_vehicle_id.isnot(None),
            Order.assigned_at.isnot(None)
        ).order_by(Order.assigned_at.desc()).limit(10).all()
        
        # Vehicle utilization by type
        vehicle_stats = db.query(Vehicle.type, Vehicle.status).all()
        
        return render_template('assignment_dashboard.html', 
                             total_vehicles=total_vehicles,
                             available_vehicles=available_vehicles,
                             busy_vehicles=busy_vehicles,
                             recent_assignments=recent_assignments,
                             vehicle_stats=vehicle_stats)
    finally:
        db.close()



@app.route('/admin/add-product', methods=['GET', 'POST'])
def add_product():
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        db = get_db_session()
        try:
            new_product = Product(
                name=request.form['name'],
                description=request.form['description'],
                category=request.form['category'],
                price=float(request.form['price']),
                weight_per_unit=float(request.form['weight_per_unit']),
                size_length=float(request.form['size_length']),
                size_width=float(request.form['size_width']),
                size_height=float(request.form['size_height']),
                stock_quantity=int(request.form['stock_quantity'])
            )
            db.add(new_product)
            db.commit()
            flash('Product added successfully!')
            return redirect(url_for('admin_products'))
        except Exception as e:
            flash(f'Error adding product: {str(e)}')
            db.rollback()
        finally:
            db.close()
    
    return render_template('add_product.html')

@app.route('/admin/edit-product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            flash('Product not found')
            return redirect(url_for('admin_products'))
        
        if request.method == 'POST':
            product.name = request.form['name']
            product.description = request.form['description']
            product.category = request.form['category']
            product.price = float(request.form['price'])
            product.weight_per_unit = float(request.form['weight_per_unit'])
            product.size_length = float(request.form['size_length'])
            product.size_width = float(request.form['size_width'])
            product.size_height = float(request.form['size_height'])
            product.stock_quantity = int(request.form['stock_quantity'])
            
            db.commit()
            flash('Product updated successfully!')
            return redirect(url_for('admin_products'))
        
        return render_template('edit_product.html', product=product)
    finally:
        db.close()

@app.route('/admin/delete-product/<int:product_id>', methods=['POST'])
def delete_product(product_id):
    if 'user_id' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    
    db = get_db_session()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if product:
            product.is_active = False  # Soft delete
            db.commit()
            flash('Product deleted successfully!')
        else:
            flash('Product not found')
    finally:
        db.close()
    
    return redirect(url_for('admin_products'))

if __name__ == '__main__':
    init_db()
    init_vehicles() 
    app.run(debug=True)
