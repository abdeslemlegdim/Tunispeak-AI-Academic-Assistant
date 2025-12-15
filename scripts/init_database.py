"""
Initialize database with default data.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import init_db, get_session, TierPricing, TIER_CONFIGS
from src.config import settings
import json


def initialize_database():
    """Initialize database with tables and default data."""
    print("=" * 60)
    print("Initializing TuniSpeak Database")
    print("=" * 60)
    print()
    
    # Initialize database
    print("📊 Creating database tables...")
    engine = init_db(settings.database_url)
    print("✓ Tables created successfully")
    print()
    
    # Add tier pricing
    print("💰 Setting up tier pricing...")
    session = get_session(settings.database_url)
    
    try:
        for tier_key, tier_data in TIER_CONFIGS.items():
            existing = session.query(TierPricing).filter_by(tier=tier_key).first()
            
            if existing:
                print(f"  ⊙ {tier_data['name']} - Already exists, skipping")
            else:
                pricing = TierPricing(
                    tier=tier_key,
                    name=tier_data["name"],
                    description=tier_data["description"],
                    price_monthly=tier_data["price_monthly"],
                    price_yearly=tier_data["price_yearly"],
                    queries_per_month=tier_data["queries_per_month"],
                    features=json.dumps(tier_data["features"])
                )
                session.add(pricing)
                print(f"  ✓ {tier_data['name']} - ${tier_data['price_monthly']}/mo added")
        
        session.commit()
        print()
        print("✓ Tier pricing configured successfully")
        
    except Exception as e:
        session.rollback()
        print(f"✗ Error setting up pricing: {e}")
    finally:
        session.close()
    
    print()
    print("=" * 60)
    print("Database initialization complete!")
    print("=" * 60)
    print()
    print("Tier Summary:")
    print("-" * 60)
    for tier_key, tier_data in TIER_CONFIGS.items():
        print(f"  {tier_data['name']:12} - ${tier_data['price_monthly']:6.2f}/mo - {tier_data['description'][:40]}...")
    print()


if __name__ == "__main__":
    initialize_database()
