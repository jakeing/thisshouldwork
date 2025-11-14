#!/usr/bin/env python3

import sqlite3
from datetime import date, timedelta

# Simulate the get_engineer_name function
def get_engineer_name(username):
    """Get the full name of an engineer from their username"""
    conn = sqlite3.connect('instance/workorders.db')
    cursor = conn.cursor()
    cursor.execute('SELECT full_name FROM user WHERE username = ?', (username,))
    result = cursor.fetchone()
    conn.close()
    
    if result and result[0]:
        return result[0]
    # If no mapping found, just return the username as is
    return username

def debug_dashboard_query(username):
    """Debug the dashboard query for a specific user"""
    print(f"=== Debugging Dashboard for user: {username} ===")
    
    current_user_name = username
    current_engineer_name = get_engineer_name(current_user_name)
    
    print(f"current_user_name = '{current_user_name}'")
    print(f"current_engineer_name = '{current_engineer_name}'")
    
    conn = sqlite3.connect('instance/workorders.db')
    cursor = conn.cursor()
    
    # Simulate the SQLAlchemy query
    query = """
    SELECT work_order_id, MAX(work_date) as latest_date
    FROM time_entry 
    WHERE engineer = ?
    GROUP BY work_order_id
    ORDER BY latest_date DESC
    LIMIT 10
    """
    
    cursor.execute(query, (current_engineer_name,))
    recent_entries = cursor.fetchall()
    
    print(f"Found {len(recent_entries)} recent entries:")
    for entry in recent_entries:
        print(f"  WO_ID: {entry[0]}, Latest Date: {entry[1]}")
    
    # Get work order details
    if recent_entries:
        work_order_ids = [str(entry[0]) for entry in recent_entries]
        placeholders = ','.join(['?' for _ in work_order_ids])
        wo_query = f"SELECT id, rmj_job_number, description, status FROM work_order WHERE id IN ({placeholders})"
        cursor.execute(wo_query, work_order_ids)
        work_orders = cursor.fetchall()
        
        print(f"\nFound {len(work_orders)} work orders:")
        for wo in work_orders:
            print(f"  ID: {wo[0]}, RMJ Job: {wo[1]}, Description: {wo[2]}, Status: {wo[3]}")
    
    # Get user stats
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    
    stats_query = """
    SELECT 
        SUM(CASE WHEN work_date >= ? THEN hours_worked ELSE 0 END) as hours_this_week,
        COUNT(DISTINCT work_order_id) as total_work_orders
    FROM time_entry 
    WHERE engineer = ?
    """
    
    cursor.execute(stats_query, (week_start.strftime('%Y-%m-%d'), current_engineer_name))
    stats = cursor.fetchone()
    
    print(f"\nUser Stats:")
    print(f"  Hours this week: {stats[0] or 0}")
    print(f"  Total work orders: {stats[1] or 0}")
    
    conn.close()

if __name__ == "__main__":
    # Test with AYork
    debug_dashboard_query("AYork")
    
    print("\n" + "="*50 + "\n")
    
    # Test with a few other users for comparison
    debug_dashboard_query("CHinkle")