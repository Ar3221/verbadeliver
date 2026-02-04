# vehicle_assignment.py
import math
from typing import List, Dict, Any, Optional
from database import SessionLocal
from models import Vehicle, Order, WeatherData
from datetime import datetime

class VehicleAssignmentService:
    def __init__(self):
        pass
    
    def get_db_session(self):
        return SessionLocal()
    
    def calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calculate distance between two points using Haversine formula"""
        R = 6371  # Earth's radius in kilometers
        
        dlat = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        
        a = (math.sin(dlat/2) * math.sin(dlat/2) + 
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(dlng/2) * math.sin(dlng/2))
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = R * c
        
        return distance
    
    def is_vehicle_weather_suitable(self, vehicle_type: str, weather_info: dict) -> bool:
        """Check if vehicle type is suitable for current weather scenario"""
        if not weather_info or 'suitable_vehicles' not in weather_info:
            return True  # Default to suitable if no weather info
        
        return vehicle_type in weather_info['suitable_vehicles']
    
    def calculate_assignment_score(self, vehicle: Vehicle, order: Order, 
                             delivery_lat: float, delivery_lng: float,
                             weather_info: dict = None) -> Dict[str, Any]:
        """Calculate assignment score - always returns a score, never disqualifies"""
        score_details = {
            'total_score': 0,
            'capacity_score': 0,
            'weather_score': 0,
            'emission_score': 0,
            'cost_score': 0,
            'distance_score': 0,
            'battery_score': 0,
            'availability_score': 0,
            'reasons': []
        }
        
        # 1. Capacity Check (25% weight) - MODIFIED: Don't disqualify, just score lower
        available_capacity = vehicle.capacity - vehicle.current_load_kg
        available_packages = vehicle.max_packages - vehicle.current_packages
        
        if available_capacity >= order.total_weight and available_packages >= len(order.order_items):
            capacity_utilization = order.total_weight / vehicle.capacity
            score_details['capacity_score'] = (1 - capacity_utilization) * 25
            score_details['reasons'].append(f"Sufficient capacity ({available_capacity:.1f}kg available)")
        else:
            # Still assign a score, but much lower
            if available_capacity > 0:
                score_details['capacity_score'] = 5  # Minimal score for some capacity
                score_details['reasons'].append(f"Limited capacity ({available_capacity:.1f}kg available)")
            else:
                score_details['capacity_score'] = 1  # Minimal score even if over capacity
                score_details['reasons'].append("Over capacity - emergency assignment")
        
        # 2. Weather Suitability (20% weight)
        if self.is_vehicle_weather_suitable(vehicle.type, weather_info):
            score_details['weather_score'] = 20
            scenario_name = weather_info.get('scenario_name', 'Unknown') if weather_info else 'Default'
            score_details['reasons'].append(f"Suitable for {scenario_name} conditions")
        else:
            score_details['weather_score'] = 5  # Reduced score but not zero
            scenario_name = weather_info.get('scenario_name', 'current weather') if weather_info else 'current weather'
            score_details['reasons'].append(f"Suboptimal for {scenario_name} - proceed with caution")
        
        # 3. Environmental Impact (20% weight)
        max_emissions = 2.0
        if vehicle.emissions_per_km <= max_emissions:
            emission_efficiency = 1 - (vehicle.emissions_per_km / max_emissions)
            score_details['emission_score'] = emission_efficiency * 20
            score_details['reasons'].append(f"Low emissions ({vehicle.emissions_per_km:.2f} kg/km)")
        else:
            # High emissions but still give some score
            score_details['emission_score'] = 5
            score_details['reasons'].append(f"High emissions ({vehicle.emissions_per_km:.2f} kg/km)")
        
        # 4. Cost Efficiency (15% weight)
        max_cost = 5.0
        if vehicle.cost_per_km <= max_cost:
            cost_efficiency = 1 - (vehicle.cost_per_km / max_cost)
            score_details['cost_score'] = cost_efficiency * 15
            score_details['reasons'].append(f"Cost efficient (${vehicle.cost_per_km:.2f}/km)")
        else:
            score_details['cost_score'] = 3
            score_details['reasons'].append(f"Higher cost (${vehicle.cost_per_km:.2f}/km)")
        
        # 5. Distance Score (10% weight)
        if vehicle.current_lat and vehicle.current_lng:
            distance = self.calculate_distance(
                vehicle.current_lat, vehicle.current_lng,
                delivery_lat, delivery_lng
            )
            max_distance = 50
            if distance <= max_distance:
                distance_efficiency = 1 - (distance / max_distance)
                score_details['distance_score'] = distance_efficiency * 10
                score_details['reasons'].append(f"Close proximity ({distance:.1f}km away)")
            else:
                score_details['distance_score'] = 2
                score_details['reasons'].append(f"Distant location ({distance:.1f}km away)")
        else:
            score_details['distance_score'] = 5  # Default score if no location data
            score_details['reasons'].append("Location data unavailable")
        
        # 6. Battery Level (5% weight)
        if vehicle.battery_level:
            if vehicle.battery_level >= 20:  # Minimum safe battery level
                battery_efficiency = vehicle.battery_level / 100
                score_details['battery_score'] = battery_efficiency * 5
                score_details['reasons'].append(f"Good battery level ({vehicle.battery_level}%)")
            else:
                score_details['battery_score'] = 1
                score_details['reasons'].append(f"Low battery ({vehicle.battery_level}%) - needs charging soon")
        else:
            score_details['battery_score'] = 5  # Non-electric vehicles get full score
            score_details['reasons'].append("Non-electric vehicle")
        
        # 7. Availability Score (5% weight)
        if vehicle.status == 'available':
            load_efficiency = 1 - (vehicle.current_load_kg / vehicle.capacity)
            score_details['availability_score'] = load_efficiency * 5
            score_details['reasons'].append("Vehicle available and ready")
        else:
            score_details['availability_score'] = 1
            score_details['reasons'].append(f"Vehicle status: {vehicle.status}")
        
        # Calculate total score
        score_details['total_score'] = (
            score_details['capacity_score'] +
            score_details['weather_score'] +
            score_details['emission_score'] +
            score_details['cost_score'] +
            score_details['distance_score'] +
            score_details['battery_score'] +
            score_details['availability_score']
        )
        
        return score_details
    
    def assign_best_vehicle(self, order_id: int, delivery_lat: float, delivery_lng: float,
                          weather_info: dict = None) -> Optional[Dict]:
        """Find and assign the best available vehicle, even if score is low"""
        db = self.get_db_session()
        try:
            order = db.query(Order).filter(Order.id == order_id).first()
            if not order:
                return None
            
            # Get ALL vehicles, not just available ones
            all_vehicles = db.query(Vehicle).all()
            
            if not all_vehicles:
                return {
                    'assignment_successful': False,
                    'error': 'No vehicles found in database'
                }
            
            # Prioritize available vehicles, but consider all if needed
            available_vehicles = [v for v in all_vehicles if v.status == 'available']
            
            if not available_vehicles:
                # If no available vehicles, consider charging vehicles as backup
                charging_vehicles = [v for v in all_vehicles if v.status == 'charging']
                if charging_vehicles:
                    available_vehicles = charging_vehicles
                else:
                    return {
                        'assignment_successful': False,
                        'error': 'No vehicles available - all vehicles are busy or in maintenance'
                    }
            
            best_vehicle = None
            best_score = 0
            best_score_details = None
            all_vehicle_scores = []
            
            # Evaluate each vehicle and track scores
            for vehicle in available_vehicles:
                score_details = self.calculate_assignment_score(
                    vehicle, order, delivery_lat, delivery_lng, weather_info
                )
                
                all_vehicle_scores.append({
                    'vehicle': vehicle,
                    'score': score_details['total_score'],
                    'score_details': score_details
                })
                
                # Track the highest scoring vehicle
                if score_details['total_score'] > best_score:
                    best_score = score_details['total_score']
                    best_vehicle = vehicle
                    best_score_details = score_details
            
            # ALWAYS assign the best vehicle, regardless of score
            if best_vehicle:
                # Assign vehicle to order
                order.assigned_vehicle_id = best_vehicle.id
                order.driver_id = best_vehicle.driver_id
                order.assignment_score = best_score
                order.assignment_reason = "; ".join(best_score_details['reasons'][:3])  # Limit reasons
                order.status = 'assigned'
                order.assigned_at = datetime.utcnow()
                
                # Update vehicle status
                best_vehicle.status = 'busy'
                best_vehicle.current_load_kg = (best_vehicle.current_load_kg or 0) + order.total_weight
                best_vehicle.current_packages = (best_vehicle.current_packages or 0) + len(order.order_items)
                
                db.commit()
                
                # Determine assignment quality
                assignment_quality = "Excellent" if best_score >= 80 else \
                                   "Good" if best_score >= 60 else \
                                   "Acceptable" if best_score >= 40 else \
                                   "Suboptimal"
                
                return {
                    'vehicle': {
                        'id': best_vehicle.id,
                        'type': best_vehicle.type,
                        'driver_name': best_vehicle.driver_name,
                        'capacity': best_vehicle.capacity,
                        'emissions_per_km': best_vehicle.emissions_per_km,
                        'driver_id': best_vehicle.driver_id
                    },
                    'score': best_score,
                    'score_details': best_score_details,
                    'assignment_successful': True,
                    'assignment_quality': assignment_quality,
                    'weather_scenario': weather_info.get('scenario_name') if weather_info else None,
                    'alternatives_considered': len(all_vehicle_scores)
                }
            
            return {
                'assignment_successful': False,
                'error': 'No vehicles found in database'
            }
            
        except Exception as e:
            db.rollback()
            print(f"Error in vehicle assignment: {e}")
            return {
                'assignment_successful': False,
                'error': f'Assignment error: {str(e)}'
            }
        finally:
            db.close()
