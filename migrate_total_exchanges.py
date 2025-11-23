#!/usr/bin/env python3
"""
Database Migration: Update total_exchanges count for all users
This script will synchronize the users.total_exchanges field with the actual count from exchanges table
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager

def migrate_total_exchanges():
    """Update total_exchanges for all users based on actual exchanges"""
    db_manager = DatabaseManager()
    
    print("🔄 Starting database migration: Updating total_exchanges count...")
    print("=" * 60)
    
    try:
        # Get all users
        users_query = "SELECT id, full_name FROM users"
        users = db_manager.fetch_all(users_query, ())
        
        if not users:
            print("⚠️  No users found in database")
            return
        
        print(f"📊 Found {len(users)} users")
        print("-" * 60)
        
        total_updated = 0
        
        for user in users:
            user_id = user['id']
            full_name = user['full_name']
            
            # Get current exchange count for this user
            count_query = '''
                SELECT COUNT(*) as exchange_count
                FROM exchanges
                WHERE (initiator_id = %s OR recipient_id = %s)
                  AND (status != 'rejected' OR status IS NULL)
            '''
            result = db_manager.fetch_one(count_query, (user_id, user_id))
            exchange_count = result['exchange_count'] if result else 0
            
            # Update the user's total_exchanges field
            update_query = '''
                UPDATE users
                SET total_exchanges = %s
                WHERE id = %s
            '''
            db_manager.execute_query(update_query, (exchange_count, user_id))
            
            print(f"✅ {full_name:30} -> {exchange_count} exchange(s)")
            total_updated += 1
        
        print("-" * 60)
        print(f"✅ Migration complete! Updated {total_updated} users")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = migrate_total_exchanges()
    sys.exit(0 if success else 1)
