#!/usr/bin/env python3
"""
Demo script for IT Service Desk application
"""

from .tickets import TicketManager
from .monitor import SystemMonitor
from .reports import ReportGenerator

def create_demo_data():
    """Create demonstration data"""
    print("=== Creating Demo Data ===")
    
    tm = TicketManager()
    
    # Clear existing data for clean demo
    tm.tickets.clear()
    
    # Create sample tickets with different priorities
    demo_tickets = [
        ('Alice Johnson', 'IT', 'Server is completely down, affecting all users', 'Server Down'),
        ('Bob Smith', 'Sales', 'Cannot access internet, VPN not working', 'Internet Down'),
        ('Carol White', 'HR', 'Laptop running extremely slow, takes 10 minutes to boot', 'Laptop Slow'),
        ('David Brown', 'Finance', 'Need password reset for accounting system', 'Password Reset'),
        ('Eve Davis', 'Operations', 'Main printer not responding to print jobs', 'Printer'),
        ('Frank Miller', 'IT', 'Outlook not opening, shows error message', 'Outlook'),
        ('Grace Wilson', 'Marketing', 'Disk space full on shared drive', 'Disk Space'),
        ('Henry Taylor', 'Admin', 'High CPU usage on application server', 'CPU'),
        ('Iris Anderson', 'IT', 'Application crashes when opening reports', 'Application'),
        ('Jack Thomas', 'Finance', 'Cannot connect to database server', 'Server')
    ]
    
    created_tickets = []
    for name, dept, desc, category in demo_tickets:
        ticket = tm.create_ticket(name, dept, desc, category)
        created_tickets.append(ticket)
        print(f"Created: {ticket.ticket_id} - {category} - Priority: {ticket.priority}")
    
    # Create some problem records by repeating issues
    print("\n=== Creating Problem Records ===")
    
    # Repeat printer issue 5 times to trigger problem record
    for i in range(3):  # Already have 2, creating 3 more
        tm.create_ticket(f'User {i+1}', 'Various', 'Printer not working', 'Printer')
    
    # Show statistics
    stats = tm.get_statistics()
    print(f"\n=== Statistics ===")
    print(f"Total tickets: {stats['total_tickets']}")
    print(f"Open tickets: {stats['open_tickets']}")
    print(f"Problem records: {stats['problem_records']}")
    
    print(f"\nPriority Distribution:")
    for priority, count in stats['priority_stats'].items():
        print(f"  {priority}: {count}")
    
    # Show problem records
    problems = tm.get_problem_records()
    if problems:
        print(f"\n=== Problem Records ===")
        for problem in problems:
            print(f"Problem ID: {problem.problem_id}")
            print(f"Issue Type: {problem.issue_type}")
            print(f"Occurrences: {problem.occurrence_count}")
            print(f"Status: {problem.status}")
    
    return tm

def demo_system_monitoring():
    """Demonstrate system monitoring"""
    print("\n=== System Monitoring Demo ===")
    
    monitor = SystemMonitor()
    
    # Get system metrics
    cpu_usage = monitor.get_cpu_usage()
    memory_info = monitor.get_memory_usage()
    disk_info = monitor.get_disk_usage()
    
    print(f"CPU Usage: {cpu_usage:.1f}%")
    print(f"Memory Usage: {memory_info['percent']:.1f}% ({memory_info['used_gb']:.1f}GB used)")
    print(f"Disk Usage: {disk_info['percent']:.1f}% ({disk_info['free_gb']:.1f}GB free)")
    
    # Check thresholds
    cpu_alert, _ = monitor.check_cpu_threshold()
    memory_alert, _ = monitor.check_memory_threshold()
    disk_alert, _ = monitor.check_disk_threshold()
    
    if cpu_alert or memory_alert or disk_alert:
        print("\nALERT: System thresholds exceeded!")
    else:
        print("\nAll system metrics within normal thresholds.")

def demo_reports(tm):
    """Demonstrate report generation"""
    print("\n=== Reports Demo ===")
    
    rg = ReportGenerator(tm)
    
    # Generate daily report
    print("Generating daily report...")
    daily_report = rg.generate_daily_report()
    print("Daily report generated and saved to data/")
    
    # Generate monthly report
    print("Generating monthly report...")
    monthly_report = rg.generate_monthly_report()
    print("Monthly report generated and saved to data/")
    
    # Generate SLA report
    print("Generating SLA report...")
    sla_report = rg.generate_sla_report()
    print("SLA report generated")

def main():
    """Main demo function"""
    print("=== IT Service Desk Application Demo ===")
    print("This demo showcases the key features of the Smart IT Service Desk system.\n")
    
    # Create demo data
    tm = create_demo_data()
    
    # Demonstrate system monitoring
    demo_system_monitoring()
    
    # Demonstrate reporting
    demo_reports(tm)
    
    print("\n=== Demo Complete ===")
    print("To run the full application, execute: python main.py")
    print("All data files are stored in the 'data/' directory.")

if __name__ == "__main__":
    main()
