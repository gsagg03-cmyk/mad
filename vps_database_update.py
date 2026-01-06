#!/usr/bin/env python3
"""
VPS Database Update Script
Updates database schema with new features:
- term_name in MonthlyExam table (Bengali exam terms)
- roll_number in User table (student roll numbers)
"""

import sqlite3
import sys
from datetime import datetime

DB_PATH = '/var/www/madrasha/instance/madrasha.db'

def check_column_exists(cursor, table_name, column_name):
    """Check if a column exists in a table using SQLite PRAGMA"""
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    return any(col[1] == column_name for col in columns)

def backup_database():
    """Create a backup of the database before migration"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = f'/var/www/madrasha/backups/madrasha_before_update_{timestamp}.db'
    
    print(f"📦 Creating backup at {backup_path}...")
    import shutil
    try:
        shutil.copy2(DB_PATH, backup_path)
        print(f"✅ Backup created successfully")
        return backup_path
    except Exception as e:
        print(f"❌ Backup failed: {e}")
        return None

def migrate_term_name():
    """Add term_name column to monthly_exams table"""
    print("\n🔧 Migrating monthly_exams table...")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if column exists
        if check_column_exists(cursor, 'monthly_exams', 'term_name'):
            print("⏭️  term_name column already exists in monthly_exams table")
        else:
            # Add term_name column
            cursor.execute("""
                ALTER TABLE monthly_exams 
                ADD COLUMN term_name VARCHAR(100)
            """)
            conn.commit()
            print("✅ Added term_name column to monthly_exams table")
            
            # Update existing records with default term name
            cursor.execute("""
                UPDATE monthly_exams 
                SET term_name = 'মাসিক পরীক্ষা'
                WHERE term_name IS NULL
            """)
            conn.commit()
            print("✅ Updated existing monthly exams with default term name")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error migrating monthly_exams: {e}")
        conn.rollback()
        conn.close()
        return False

def migrate_roll_number():
    """Add roll_number column to users table"""
    print("\n🔧 Migrating users table...")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if column exists
        if check_column_exists(cursor, 'users', 'roll_number'):
            print("⏭️  roll_number column already exists in users table")
        else:
            # Add roll_number column
            cursor.execute("""
                ALTER TABLE users 
                ADD COLUMN roll_number INTEGER
            """)
            conn.commit()
            print("✅ Added roll_number column to users table")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error migrating users: {e}")
        conn.rollback()
        conn.close()
        return False

def verify_migrations():
    """Verify that all migrations were applied successfully"""
    print("\n🔍 Verifying migrations...")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    success = True
    
    # Check term_name
    if check_column_exists(cursor, 'monthly_exams', 'term_name'):
        print("✅ term_name column verified in monthly_exams")
    else:
        print("❌ term_name column missing in monthly_exams")
        success = False
    
    # Check roll_number
    if check_column_exists(cursor, 'users', 'roll_number'):
        print("✅ roll_number column verified in users")
    else:
        print("❌ roll_number column missing in users")
        success = False
    
    conn.close()
    return success

def main():
    print("=" * 60)
    print("🚀 VPS Database Update Script")
    print("=" * 60)
    print("\nThis script will update the database with new features:")
    print("  1. Bengali exam terms (term_name in monthly_exams)")
    print("  2. Roll number system (roll_number in users)")
    print("\n" + "=" * 60)
    
    # Create backup
    backup_path = backup_database()
    if not backup_path:
        print("\n⚠️  WARNING: Backup failed! Continue anyway? (yes/no): ", end="")
        response = input().strip().lower()
        if response != 'yes':
            print("❌ Migration cancelled")
            sys.exit(1)
    
    # Run migrations
    success = True
    
    if not migrate_term_name():
        success = False
    
    if not migrate_roll_number():
        success = False
    
    # Verify migrations
    if success:
        if verify_migrations():
            print("\n" + "=" * 60)
            print("✅ ALL MIGRATIONS COMPLETED SUCCESSFULLY")
            print("=" * 60)
            print("\n📝 Next steps:")
            print("  1. Restart gunicorn: sudo systemctl restart madrasha")
            print("  2. Check application logs: sudo journalctl -u madrasha -f")
            print("  3. Test the new features on the website")
            if backup_path:
                print(f"\n💾 Backup location: {backup_path}")
            sys.exit(0)
        else:
            print("\n❌ Verification failed!")
            sys.exit(1)
    else:
        print("\n❌ Some migrations failed!")
        if backup_path:
            print(f"\n💾 You can restore from backup: {backup_path}")
        sys.exit(1)

if __name__ == "__main__":
    main()
