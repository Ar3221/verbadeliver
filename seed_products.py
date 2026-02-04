# seed_products.py
from database import SessionLocal
from models import Product

def seed_initial_products():
    """Seed database with initial products"""
    db = SessionLocal()
    try:
        if db.query(Product).count() == 0:
            initial_products = [
                {
                    "name": "iPhone 15 Pro",
                    "description": "Latest iPhone with advanced features",
                    "category": "Electronics",
                    "price": 999.99,
                    "weight_per_unit": 0.187,
                    "size_length": 14.67,
                    "size_width": 7.09,
                    "size_height": 0.83,
                    "stock_quantity": 50
                },
                {
                    "name": "Samsung 55\" Smart TV",
                    "description": "4K Ultra HD Smart TV",
                    "category": "Electronics",
                    "price": 599.99,
                    "weight_per_unit": 15.5,
                    "size_length": 123.0,
                    "size_width": 71.0,
                    "size_height": 8.0,
                    "stock_quantity": 25
                },
                # Add more products as needed
            ]
            
            for product_data in initial_products:
                product = Product(**product_data)
                db.add(product)
            
            db.commit()
            print(f"✅ Seeded {len(initial_products)} products")
        else:
            print("✅ Products already exist, skipping seed")
    finally:
        db.close()

if __name__ == "__main__":
    seed_initial_products()
