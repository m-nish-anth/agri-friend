import os
import sys

# Ensure backend folder is in PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "backend")))

from app.main import engine
from app.models.db_models import Base, FarmerProfile, BatchRecord
from sqlalchemy.orm import sessionmaker

def run_diagnostics():
    print("=========================================")
    print("DATABASE CHECK")
    print("=========================================")
    
    # Initialize the database and create tables
    Base.metadata.create_all(bind=engine)
    
    db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "backend", "data", "phl.db"))
    print(f"Database file path: {db_path}")
    print(f"Database file exists: {os.path.exists(db_path)}")
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    try:
        farmer_count = session.query(FarmerProfile).count()
        batch_count = session.query(BatchRecord).count()
        print(f"FarmerProfile table query check: SUCCESS (Count: {farmer_count})")
        print(f"BatchRecord table query check: SUCCESS (Count: {batch_count})")
    except Exception as e:
        print(f"Database query check: FAILED with error: {e}")
    finally:
        session.close()
        
    print("\n=========================================")
    print("AGENT ROUTING CHECK")
    print("=========================================")
    
    # Import AgentManager from the requested path
    from app.core.agent_manager import AgentManager
    
    manager = AgentManager()
    
    test_cases = [
        {
            "query": "I harvested tomatoes yesterday, temp is 32C and humidity is 85%. What is the risk?",
            "data": {"temp": 32.0, "humidity": 85.0, "days": 1}
        },
        {
            "query": "Check this photo of my onions.",
            "data": {"image_bytes": b"fake_onion_image_bytes_here"}
        },
        {
            "query": "What are the current mandi prices for Paddy in Mandya?",
            "data": {"quantity_kg": 100.0, "price_per_kg": 25.50, "storage_cost_per_kg": 0.5, "days": 10, "spoilage_risk_percent": 15.0}
        }
    ]
    
    for i, tc in enumerate(test_cases, start=1):
        print(f"\n--- Test Case {i} ---")
        print(f"Query: '{tc['query']}'")
        try:
            result = manager.route_query(tc["query"], tc["data"])
            agent_name = result.get("agent_data", {}).get("agent", "Unknown")
            print(f"Assigned Agent: {agent_name}")
            print("Output Payload:")
            print(result)
        except Exception as e:
            print(f"Routing failed with error: {e}")

if __name__ == "__main__":
    run_diagnostics()
