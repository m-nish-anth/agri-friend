import hashlib
import random

def get_market_context(crop: str, district: str, lang: str = "English") -> dict:
    """
    Returns a raw data dictionary of market context, B2B/B2C prices, storage costs, and weather.
    """
    crop_lower = crop.lower() if crop else "paddy"
    district_lower = district.lower() if district else "mandya"
    
    # 1. Base storage cost per kg/month
    storage_costs = {
        "tomato": 2.50,
        "mango": 2.50,
        "paddy": 1.00,
        "onion": 1.00,
        "sugarcane": 1.00,
        "ragi": 0.40,
        "coffee": 0.40,
        "maize": 0.80,
        "arecanut": 1.50,
        "cotton": 1.20,
        "turmeric": 1.00,
        "banana": 3.00,
        "chilli": 1.80
    }
    base_storage_cost = storage_costs.get(crop_lower, 1.00)
    
    # Base prices for calculation
    base_prices = {
        "paddy": 25.0,
        "tomato": 40.0,
        "onion": 60.0,
        "ragi": 35.0,
        "coffee": 300.0,
        "mango": 80.0,
        "sugarcane": 3.0,
        "maize": 22.0,
        "arecanut": 450.0,
        "cotton": 65.0,
        "turmeric": 120.0,
        "banana": 30.0,
        "chilli": 180.0
    }
    base_price = base_prices.get(crop_lower, 50.0)
    
    # Deterministic generation
    seed_str = f"{crop_lower}_{district_lower}"
    hash_val = int(hashlib.md5(seed_str.encode('utf-8')).hexdigest(), 16)
    rng = random.Random(hash_val)
    
    # 2. B2B and B2C prices
    district_multiplier = 0.9 + (rng.random() * 0.2)
    b2b_price = round(base_price * district_multiplier, 2)
    b2c_price = round(b2b_price * (1.3 + rng.random() * 0.1), 2)
    
    # 3. Volatility index
    volatility_index = round(rng.uniform(1.0, 15.0), 2)
    
    # 4. Mock Weather
    temp = round(rng.uniform(20.0, 40.0), 1)
    humidity = round(rng.uniform(40.0, 90.0), 1)
    
    # Historical prices to support UI chart
    history = []
    price_cursor = b2b_price
    for _ in range(5):
        history.append(round(price_cursor, 2))
        change = rng.uniform(-0.05, 0.05)
        price_cursor = price_cursor / (1 + change)
    history.reverse()
    trend = "upward" if history[-1] >= history[0] else "downward"
    
    return {
        "crop": crop.capitalize() if crop else "Paddy",
        "district": district.capitalize() if district else "Mandya",
        "base_storage_cost_per_kg_month": base_storage_cost,
        "historical_price_volatility_percent": volatility_index,
        "current_b2b_price": b2b_price,
        "current_b2c_price": b2c_price,
        "current_price_per_kg": b2b_price, # Alias for UI backwards compatibility
        "historical_prices": history,
        "trend": trend,
        "local_weather": {
            "temp_c": temp,
            "humidity_percent": humidity
        },
        "lang": lang
    }
