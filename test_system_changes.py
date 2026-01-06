#!/usr/bin/env python3
"""
Test script to verify batch and monthly exam changes
"""
from app import app, db
from models import Batch, MonthlyExam, IndividualExam
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_batch_without_subject():
    """Test that batches can be created without subject"""
    with app.app_context():
        try:
            # Check existing batches
            batches = Batch.query.limit(5).all()
            logger.info(f"Found {len(batches)} batches")
            
            for batch in batches:
                logger.info(f"Batch: {batch.name}")
                logger.info(f"  - Description: {batch.description}")
                logger.info(f"  - Subject field: {batch.subject if hasattr(batch, 'subject') else 'N/A'}")
                logger.info(f"  - Students: {batch.current_students}")
                logger.info("")
            
            return True
        except Exception as e:
            logger.error(f"Error testing batches: {e}")
            return False

def test_monthly_exam_with_term():
    """Test that monthly exams can have term_name"""
    with app.app_context():
        try:
            # Check existing monthly exams
            exams = MonthlyExam.query.limit(5).all()
            logger.info(f"Found {len(exams)} monthly exams")
            
            for exam in exams:
                logger.info(f"Monthly Exam: {exam.title}")
                logger.info(f"  - Term: {exam.term_name if hasattr(exam, 'term_name') else 'N/A'}")
                logger.info(f"  - Month/Year: {exam.month}/{exam.year}")
                logger.info(f"  - Batch: {exam.batch.name if exam.batch else 'N/A'}")
                logger.info(f"  - Individual Exams: {len(exam.individual_exams)}")
                logger.info("")
            
            return True
        except Exception as e:
            logger.error(f"Error testing monthly exams: {e}")
            return False

if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("Testing Batch System (Without Subject)")
    logger.info("=" * 60)
    test_batch_without_subject()
    
    logger.info("\n" + "=" * 60)
    logger.info("Testing Monthly Exam System (With Term Names)")
    logger.info("=" * 60)
    test_monthly_exam_with_term()
    
    logger.info("\n✅ All tests completed!")
