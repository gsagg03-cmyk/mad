#!/usr/bin/env python3
"""
Test script for Annual Exam Roll Number System
Demonstrates how roll numbers work across different exam types
"""
from app import app
from models import MonthlyExam, MonthlyRanking, Batch
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def demonstrate_exam_flow():
    """Demonstrate how the exam system works with roll numbers"""
    with app.app_context():
        logger.info("=" * 70)
        logger.info("📚 MONTHLY EXAM SYSTEM - ROLL NUMBER FLOW")
        logger.info("=" * 70)
        
        # Get sample data
        exams = MonthlyExam.query.limit(10).all()
        
        if not exams:
            logger.info("⚠️  No exams found in database. Create some exams first.")
            return
        
        logger.info("\n✨ Available Exam Types:")
        logger.info("1. প্রথম সাময়িক পরীক্ষা (First Terminal Exam)")
        logger.info("2. দ্বিতীয় সাময়িক পরীক্ষা (Second Terminal Exam)")
        logger.info("3. বার্ষিক পরীক্ষা (Annual Exam) - ⭐ Roll numbers reset based on rank")
        logger.info("4. প্রি-টেস্ট পরীক্ষা (Pre-Test)")
        logger.info("5. মডেল টেস্ট (Model Test)")
        
        logger.info("\n" + "=" * 70)
        logger.info("📋 EXISTING EXAMS IN DATABASE:")
        logger.info("=" * 70)
        
        for exam in exams:
            batch_name = exam.batch.name if exam.batch else "N/A"
            term_display = exam.term_name if exam.term_name else "Not set"
            
            logger.info(f"\n📝 {exam.title}")
            logger.info(f"   Batch: {batch_name}")
            logger.info(f"   Term: {term_display}")
            logger.info(f"   Month/Year: {exam.month}/{exam.year}")
            
            # Check if this is Annual Exam
            is_annual = exam.term_name == 'বার্ষিক পরীক্ষা'
            if is_annual:
                logger.info("   ⭐ ANNUAL EXAM - Roll numbers will be reassigned based on ranking!")
            
            # Get rankings for this exam
            rankings = MonthlyRanking.query.filter_by(
                monthly_exam_id=exam.id,
                is_final=True
            ).order_by(MonthlyRanking.position).limit(10).all()
            
            if rankings:
                logger.info(f"   📊 Top {len(rankings)} Students:")
                for rank in rankings:
                    roll_display = f"Roll {rank.roll_number}" if rank.roll_number else "No roll"
                    logger.info(f"      {rank.position}. {roll_display} - Score: {rank.final_total:.1f}/{rank.max_possible_total:.1f}")
            else:
                logger.info("   ⚠️  No rankings generated yet")
        
        logger.info("\n" + "=" * 70)
        logger.info("🔄 HOW ROLL NUMBERS WORK:")
        logger.info("=" * 70)
        logger.info("1. Regular Exams: Students keep their previous roll numbers")
        logger.info("2. New Students: Get roll number based on their current rank")
        logger.info("3. বার্ষিক পরীক্ষা (Annual Exam): ALL roll numbers reset!")
        logger.info("   - 1st rank student → Roll Number 1")
        logger.info("   - 2nd rank student → Roll Number 2")
        logger.info("   - 3rd rank student → Roll Number 3")
        logger.info("   - And so on...")
        logger.info("")
        logger.info("4. After Annual Exam, new roll numbers carry forward to next exams")
        
        logger.info("\n" + "=" * 70)
        logger.info("✅ System Ready!")
        logger.info("=" * 70)

if __name__ == '__main__':
    demonstrate_exam_flow()
