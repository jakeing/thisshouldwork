#!/usr/bin/env python3

# Test the exact dashboard query logic
import sys
import os
sys.path.append(os.path.dirname(__file__))

from app import app, db, TimeEntry, WorkOrder, User, get_engineer_name
from datetime import date, timedelta

def test_dashboard_query(username):
    with app.app_context():
        print(f"=== Testing Dashboard Query for {username} ===")
        
        # Simulate session data
        current_user_name = username
        current_engineer_name = get_engineer_name(current_user_name)
        
        print(f"current_user_name: '{current_user_name}'")
        print(f"current_engineer_name: '{current_engineer_name}'")
        
        # Test the exact query from my_dashboard
        recent_entries = db.session.query(
            TimeEntry.work_order_id,
            db.func.max(TimeEntry.work_date).label('latest_date')
        ).filter(
            TimeEntry.engineer == current_engineer_name
        ).group_by(
            TimeEntry.work_order_id
        ).order_by(
            db.desc('latest_date')
        ).limit(10).all()
        
        print(f"Found {len(recent_entries)} recent entries")
        for entry in recent_entries[:3]:
            print(f"  WO_ID: {entry.work_order_id}, Latest Date: {entry.latest_date}")
        
        # Get the actual work orders
        work_order_ids = [entry.work_order_id for entry in recent_entries]
        print(f"Work order IDs: {work_order_ids[:5]}...")  # Show first 5
        
        recent_work_orders = WorkOrder.query.filter(WorkOrder.id.in_(work_order_ids)).all()
        print(f"Found {len(recent_work_orders)} work orders from DB")
        
        # Sort the work orders by the same order as recent_entries
        work_order_dict = {wo.id: wo for wo in recent_work_orders}
        print(f"Work order dict has {len(work_order_dict)} entries")
        
        final_work_orders = [work_order_dict[entry.work_order_id] for entry in recent_entries if entry.work_order_id in work_order_dict]
        print(f"Final work orders list has {len(final_work_orders)} entries")
        
        # Show some work orders
        for i, wo in enumerate(final_work_orders[:3]):
            print(f"  WO {i+1}: ID={wo.id}, RMJ={wo.rmj_job_number}, Status={wo.status}")
        
        # Get total hours for each work order by this user
        work_order_hours = {}
        for wo in final_work_orders:
            total_hours = db.session.query(db.func.sum(TimeEntry.hours_worked)).filter(
                TimeEntry.work_order_id == wo.id,
                TimeEntry.engineer == current_engineer_name
            ).scalar() or 0
            work_order_hours[wo.id] = total_hours
        
        print(f"Work order hours calculated for {len(work_order_hours)} work orders")
        
        # Get user's stats for the dashboard
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        
        # Hours logged this week
        hours_this_week = db.session.query(db.func.sum(TimeEntry.hours_worked)).filter(
            TimeEntry.engineer == current_engineer_name,
            TimeEntry.work_date >= week_start
        ).scalar() or 0
        
        # Total work orders worked on
        total_work_orders = db.session.query(WorkOrder).join(
            TimeEntry, WorkOrder.id == TimeEntry.work_order_id
        ).filter(TimeEntry.engineer == current_engineer_name).distinct().count()
        
        print(f"Stats - Hours this week: {hours_this_week}, Total WOs: {total_work_orders}")
        
        return {
            'recent_work_orders': final_work_orders,
            'work_order_hours': work_order_hours,
            'hours_this_week': hours_this_week,
            'total_work_orders': total_work_orders
        }

if __name__ == "__main__":
    result = test_dashboard_query("AYork")
    print(f"\n=== FINAL RESULT ===")
    print(f"recent_work_orders length: {len(result['recent_work_orders'])}")
    print(f"Should show on dashboard: {'YES' if result['recent_work_orders'] else 'NO'}")