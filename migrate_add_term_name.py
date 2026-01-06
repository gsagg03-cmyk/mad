#!/usr/bin/env python3
"""
Migration script to add term_name column to monthly_exams table
"""
from app import app, db
from models import MonthlyExam
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def migrate_add_term_name():
    """Add term_name column to monthly_exams table if it doesn't exist"""
    with app.app_context():
        try:
            # Check if column exists
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('monthly_exams')]
            
            if 'term_name' in columns:
                logger.info("✅ term_name column already exists in monthly_exams table")
                return True
            
            # Add the column
            logger.info("Adding term_name column to monthly_exams table...")
            with db.engine.connect() as conn:
                conn.execute(text(
                    "ALTER TABLE monthly_exams ADD COLUMN term_name VARCHAR(100)"
                ))
                conn.commit()
            
            logger.info("✅ Successfully added term_name column to monthly_exams table")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error adding term_name column: {e}")
            return False

if __name__ == '__main__':
    logger.info("Starting migration: Add term_name to monthly_exams")
    success = migrate_add_term_name()
    
    if success:
        logger.info("✅ Migration completed successfully!")
    else:
        logger.error("❌ Migration failed!")
        exit(1)
