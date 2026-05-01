#!/usr/bin/env python3
"""
Test script for the IT Service Desk application
"""

from .tickets import TicketManager
from .monitor import SystemMonitor
from .reports import ReportGenerator
from .utils import Logger, FileManager

def test_basic_functionality():
    """Test basic application functionality"""
    print("=== Testing IT Service Desk Application ===")
    
    # Test TicketManager
    print("\n1. Testing TicketManager...")
    tm = TicketManager()
    print("   TicketManager created successfully")
    
    # Test creating tickets
    ticket1 = tm.create_ticket("John Doe", "IT", "Laptop is running very slow", "Laptop")
    print(f"   Ticket created: {ticket1.ticket_id} (Priority: {ticket1.priority})")
    
    ticket2 = tm.create_ticket("Jane Smith", "HR", "Server is down", "Server")
    print(f"   Ticket created: {ticket2.ticket_id} (Priority: {ticket2.priority})")
    
    ticket3 = tm.create_ticket("Bob Wilson", "Finance", "Need password reset", "Password")
    print(f"   Ticket created: {ticket3.ticket_id} (Priority: {ticket3.priority})")
    
    # Test SystemMonitor
    print("\n2. Testing SystemMonitor...")
    monitor = SystemMonitor(tm)
    print("   SystemMonitor created successfully")
    
    cpu_usage = monitor.get_cpu_usage()
    print(f"   CPU Usage: {cpu_usage:.1f}%")
    
    memory_info = monitor.get_memory_usage()
    print(f"   Memory Usage: {memory_info['percent']:.1f}%")
    
    disk_info = monitor.get_disk_usage()
    print(f"   Disk Usage: {disk_info['percent']:.1f}%")
    
    # Test ReportGenerator
    print("\n3. Testing ReportGenerator...")
    rg = ReportGenerator(tm)
    print("   ReportGenerator created successfully")
    
    # Test statistics
    stats = tm.get_statistics()
    print(f"   Total tickets: {stats['total_tickets']}")
    print(f"   Open tickets: {stats['open_tickets']}")
    print(f"   Closed tickets: {stats['closed_tickets']}")
    
    # Test file operations
    print("\n4. Testing file operations...")
    logger = Logger()
    logger.log_event("Test application run")
    print("   Logger working successfully")
    
    file_manager = FileManager()
    file_info = file_manager.get_file_info()
    print(f"   Data files checked: {len(file_info)} files")
    
    print("\n=== All tests completed successfully! ===")
    print("The IT Service Desk application is ready to use.")
    print("\nTo run the main application, execute: python main.py")

if __name__ == "__main__":
    test_basic_functionality()
