#!/usr/bin/env python3
import os
import json
import sys
from datetime import datetime, timedelta
import argparse
from collections import defaultdict

def parse_log_line(line):
    """Parse a log line and extract timestamp, level, and message"""
    try:
        # Expected format: [LEVEL] YYYY-MM-DD HH:MM:SS - Message
        parts = line.split('] ', 1)
        if len(parts) != 2:
            return None
        
        level = parts[0].strip('[')
        rest = parts[1]
        
        # Split timestamp and message
        timestamp_str, message = rest.split(' - ', 1)
        timestamp = datetime.strptime(timestamp_str.strip(), '%Y-%m-%d %H:%M:%S')
        
        return {
            'timestamp': timestamp,
            'level': level,
            'message': message.strip()
        }
    except Exception:
        return None

def analyze_frontend_logs(log_file, hours=24):
    """Analyze frontend logs for the specified time period"""
    if not os.path.exists(log_file):
        print(f"Frontend log file not found: {log_file}")
        return
    
    cutoff_time = datetime.now() - timedelta(hours=hours)
    
    # Counters for analysis
    error_count = 0
    sidebar_events = defaultdict(int)
    timer_events = defaultdict(int)
    slow_operations = []
    
    print(f"\nAnalyzing frontend logs from the past {hours} hours...")
    
    with open(log_file, 'r') as f:
        for line in f:
            entry = parse_log_line(line)
            if not entry or entry['timestamp'] < cutoff_time:
                continue
            
            if entry['level'] == 'ERROR':
                error_count += 1
                print(f"\nError found: {entry['message']}")
            
            if '[Sidebar]' in entry['message']:
                event = entry['message'].split('[Sidebar]')[1].strip()
                sidebar_events[event] += 1
            
            if '[Timer]' in entry['message']:
                event = entry['message'].split('[Timer]')[1].strip()
                timer_events[event] += 1
    
    print("\nSidebar Events Summary:")
    for event, count in sidebar_events.items():
        print(f"  {event}: {count}")
    
    print("\nTimer Events Summary:")
    for event, count in timer_events.items():
        print(f"  {event}: {count}")
    
    print(f"\nTotal Errors: {error_count}")

def analyze_dashboard_logs(log_file, hours=24):
    """Analyze dashboard logs for the specified time period"""
    if not os.path.exists(log_file):
        print(f"Dashboard log file not found: {log_file}")
        return
    
    cutoff_time = datetime.now() - timedelta(hours=hours)
    
    # Counters for analysis
    view_access = defaultdict(int)
    timer_events = defaultdict(int)
    errors = defaultdict(int)
    
    print(f"\nAnalyzing dashboard logs from the past {hours} hours...")
    
    with open(log_file, 'r') as f:
        for line in f:
            entry = parse_log_line(line)
            if not entry or entry['timestamp'] < cutoff_time:
                continue
            
            message = entry['message']
            
            if "View accessed:" in message:
                view = message.split("View accessed:")[1].strip()
                view_access[view] += 1
            
            if "Timer event:" in message:
                event = message.split("Timer event:")[1].strip()
                timer_events[event] += 1
            
            if entry['level'] == 'ERROR':
                error_type = message.split(':')[0] if ':' in message else 'Unknown'
                errors[error_type] += 1
    
    print("\nView Access Summary:")
    for view, count in view_access.items():
        print(f"  {view}: {count}")
    
    print("\nTimer Events Summary:")
    for event, count in timer_events.items():
        print(f"  {event}: {count}")
    
    print("\nErrors Summary:")
    for error, count in errors.items():
        print(f"  {error}: {count}")

def main():
    parser = argparse.ArgumentParser(description='Analyze application logs')
    parser.add_argument('--hours', type=int, default=24,
                      help='Number of hours to analyze (default: 24)')
    args = parser.parse_args()
    
    # Define log file paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    frontend_log = os.path.join(base_dir, 'logs', 'frontend.log')
    dashboard_log = os.path.join(base_dir, 'logs', 'dashboard.log')
    
    print("Log Analysis Report")
    print("=" * 50)
    
    analyze_frontend_logs(frontend_log, args.hours)
    analyze_dashboard_logs(dashboard_log, args.hours)

if __name__ == '__main__':
    main()
