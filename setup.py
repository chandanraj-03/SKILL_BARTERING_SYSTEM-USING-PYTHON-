"""
Quick Setup Script for Skill Bartering System
Initializes database tables with advanced features
"""

from database.db_manager import DatabaseManager

def setup_database():
    """Initialize all database tables"""
    print("🚀 Setting up Skill Bartering System...")
    print("=" * 50)
    
    try:
        db_manager = DatabaseManager()
        db_manager.initialize_database()
        
        print("\n✅ Database tables created successfully!")
        print("\n📊 Tables created:")
        print("   ✓ users")
        print("   ✓ skills")
        print("   ✓ exchanges")
        print("   ✓ exchange_participants")
        print("   ✓ messages")
        print("   ✓ ratings")
        print("   ✓ user_achievements")
        print("   ✓ skill_endorsements")
        print("   ✓ activity_feed")
        print("   ✓ user_stats")
        
        print("\n🎉 Setup complete! You can now run the app:")
        print("   streamlit run app.py")
        print("\n" + "=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error during setup: {str(e)}")
        print("\n💡 Make sure MySQL is running and config/config.py is set up correctly.")
        return False
    
    return True

if __name__ == "__main__":
    setup_database()
