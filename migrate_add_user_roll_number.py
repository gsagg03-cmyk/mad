#!/usr/bin/env python3
"""
Migration: Add roll_number column to users table
"""
from app import app, db
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def migrate():
    """Add roll_number column to users table"""
    with app.app_context():
        try:
            # Check if column already exists (SQLite compatible)
            result = db.session.execute(text("PRAGMA table_info(users)"))
            columns = [row[1] for row in result.fetchall()]
            
            if 'roll_number' in columns:
                logger.info("✅ roll_number column already exists in users table")
                return True
            
            # Add the column
            logger.info("Adding roll_number column to users table...")
            db.session.execute(text("""
                ALTER TABLE users 
                ADD COLUMN roll_number INTEGER NULL
            """))
            db.session.commit()
            
            logger.info("✅ Successfully added roll_number column to users table")
            return True
            
        except Exception as e:
            logger.error(f"❌ Migration failed: {e}")
            db.session.rollback()
            return False

if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("Starting migration: Add roll_number to users table")
    logger.info("=" * 60)
    
    if migrate():
        logger.info("\n✅ Migration completed successfully!")
    else:
        logger.info("\n❌ Migration failed!")
