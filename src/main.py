#!/usr/bin/env python3
"""
Smart IT Service Desk & System Monitoring Automation
Main entry point for the application
"""

import os
import sys
from datetime import datetime
from .tickets import TicketManager
from .monitor import SystemMonitor
from .reports import ReportGenerator
from .utils import Logger, FileManager

class ITServiceDesk:
    def __init__(self):
        self.ticket_manager = TicketManager()
        self.system_monitor = SystemMonitor()
        self.report_generator = ReportGenerator()
        self.logger = Logger()
        self.file_manager = FileManager()
        
    def display_menu(self):
        """Display main menu options"""
        print("\n" + "="*60)
        print("SMART IT SERVICE DESK ")
        print("="*60)
        print("1. Create Ticket")
        print("2. View All Tickets")
        print("3. Search Ticket by ID")
        print("4. Update Ticket Status")
        print("5. Close Ticket")
        print("6. Delete Ticket")
        print("7. System Monitoring")
        print("8. Generate Daily Report")
        print("9. Generate Monthly Report")
        print("10. View Problem Records")
        print("11. Exit")
        print("="*60)
        
    def run(self):
        """Main application loop"""
        self.logger.log_event("Application started")
        
        try:
            while True:
                self.display_menu()
                choice = input("Enter your choice (1-11): ").strip()
                
                if choice == '1':
                    self.create_ticket()
                elif choice == '2':
                    self.view_all_tickets()
                elif choice == '3':
                    self.search_ticket()
                elif choice == '4':
                    self.update_ticket_status()
                elif choice == '5':
                    self.close_ticket()
                elif choice == '6':
                    self.delete_ticket()
                elif choice == '7':
                    self.system_monitoring()
                elif choice == '8':
                    self.generate_daily_report()
                elif choice == '9':
                    self.generate_monthly_report()
                elif choice == '10':
                    self.view_problem_records()
                elif choice == '11':
                    print("Thank you for using Smart IT Service Desk!")
                    self.logger.log_event("Application closed")
                    break
                else:
                    print("Invalid choice! Please enter a number between 1-11.")
                    
        except KeyboardInterrupt:
            print("\n\nApplication interrupted by user.")
            self.logger.log_event("Application interrupted")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            self.logger.log_event(f"Critical error: {e}")
    
    def create_ticket(self):
        """Create a new support ticket"""
        try:
            print("\n--- Create New Ticket ---")
            
            employee_name = input("Employee Name: ").strip()
            if not employee_name:
                raise ValueError("Employee name cannot be empty")
                
            department = input("Department: ").strip()
            if not department:
                raise ValueError("Department cannot be empty")
                
            issue_description = input("Issue Description: ").strip()
            if not issue_description:
                raise ValueError("Issue description cannot be empty")
                
            category = input("Category (e.g., Server, Internet, Laptop, Password, Printer, Application): ").strip()
            if not category:
                raise ValueError("Category cannot be empty")
            
            ticket = self.ticket_manager.create_ticket(
                employee_name, department, issue_description, category
            )
            
            print(f"\nTicket created successfully!")
            print(f"Ticket ID: {ticket.ticket_id}")
            print(f"Priority: {ticket.priority}")
            print(f"Status: {ticket.status}")
            
            self.logger.log_event(f"Ticket created: {ticket.ticket_id}")
            
        except ValueError as e:
            print(f"Error: {e}")
            self.logger.log_event(f"Ticket creation error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")
            self.logger.log_event(f"Unexpected error in create_ticket: {e}")
    
    def view_all_tickets(self):
        """Display all tickets"""
        try:
            tickets = self.ticket_manager.get_all_tickets()
            if not tickets:
                print("No tickets found.")
                return
                
            print("\n--- All Tickets ---")
            for ticket in tickets:
                print(f"\nID: {ticket.ticket_id}")
                print(f"Employee: {ticket.employee_name}")
                print(f"Department: {ticket.department}")
                print(f"Category: {ticket.category}")
                print(f"Priority: {ticket.priority}")
                print(f"Status: {ticket.status}")
                print(f"Created: {ticket.created_date}")
                print(f"Description: {ticket.issue_description[:50]}...")
                print("-" * 40)
                
        except Exception as e:
            print(f"Error viewing tickets: {e}")
            self.logger.log_event(f"Error viewing tickets: {e}")
    
    def search_ticket(self):
        """Search for a specific ticket by ID"""
        try:
            ticket_id = input("Enter Ticket ID: ").strip()
            if not ticket_id:
                raise ValueError("Ticket ID cannot be empty")
                
            ticket = self.ticket_manager.get_ticket(ticket_id)
            if ticket:
                print("\n--- Ticket Details ---")
                print(f"ID: {ticket.ticket_id}")
                print(f"Employee: {ticket.employee_name}")
                print(f"Department: {ticket.department}")
                print(f"Category: {ticket.category}")
                print(f"Priority: {ticket.priority}")
                print(f"Status: {ticket.status}")
                print(f"Created: {ticket.created_date}")
                print(f"Description: {ticket.issue_description}")
                if hasattr(ticket, 'resolution_date'):
                    print(f"Resolution Date: {ticket.resolution_date}")
            else:
                print(f"Ticket with ID '{ticket_id}' not found.")
                
        except ValueError as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"Error searching ticket: {e}")
            self.logger.log_event(f"Error searching ticket: {e}")
    
    def update_ticket_status(self):
        """Update ticket status"""
        try:
            ticket_id = input("Enter Ticket ID: ").strip()
            if not ticket_id:
                raise ValueError("Ticket ID cannot be empty")
                
            print("\nAvailable statuses:")
            print("1. Open")
            print("2. In Progress")
            print("3. Closed")
            
            status_choice = input("Enter status choice (1-3): ").strip()
            status_map = {'1': 'Open', '2': 'In Progress', '3': 'Closed'}
            
            if status_choice not in status_map:
                raise ValueError("Invalid status choice")
                
            new_status = status_map[status_choice]
            
            if self.ticket_manager.update_ticket_status(ticket_id, new_status):
                print(f"Ticket {ticket_id} status updated to {new_status}")
                self.logger.log_event(f"Ticket {ticket_id} status updated to {new_status}")
            else:
                print(f"Ticket {ticket_id} not found.")
                
        except ValueError as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"Error updating ticket status: {e}")
            self.logger.log_event(f"Error updating ticket status: {e}")
    
    def close_ticket(self):
        """Close a ticket"""
        try:
            ticket_id = input("Enter Ticket ID to close: ").strip()
            if not ticket_id:
                raise ValueError("Ticket ID cannot be empty")
                
            if self.ticket_manager.close_ticket(ticket_id):
                print(f"Ticket {ticket_id} closed successfully")
                self.logger.log_event(f"Ticket {ticket_id} closed")
            else:
                print(f"Ticket {ticket_id} not found.")
                
        except ValueError as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"Error closing ticket: {e}")
            self.logger.log_event(f"Error closing ticket: {e}")
    
    def delete_ticket(self):
        """Delete a ticket"""
        try:
            ticket_id = input("Enter Ticket ID to delete: ").strip()
            if not ticket_id:
                raise ValueError("Ticket ID cannot be empty")
                
            confirm = input(f"Are you sure you want to delete ticket {ticket_id}? (y/N): ").strip().lower()
            if confirm == 'y':
                if self.ticket_manager.delete_ticket(ticket_id):
                    print(f"Ticket {ticket_id} deleted successfully")
                    self.logger.log_event(f"Ticket {ticket_id} deleted")
                else:
                    print(f"Ticket {ticket_id} not found.")
            else:
                print("Deletion cancelled.")
                
        except ValueError as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"Error deleting ticket: {e}")
            self.logger.log_event(f"Error deleting ticket: {e}")
    
    def system_monitoring(self):
        """Run system monitoring"""
        try:
            print("\n--- System Monitoring ---")
            self.system_monitor.check_system_health()
            
        except Exception as e:
            print(f"Error in system monitoring: {e}")
            self.logger.log_event(f"Error in system monitoring: {e}")
    
    def generate_daily_report(self):
        """Generate daily summary report"""
        try:
            print("\n--- Daily Report ---")
            report = self.report_generator.generate_daily_report()
            print(report)
            
        except Exception as e:
            print(f"Error generating daily report: {e}")
            self.logger.log_event(f"Error generating daily report: {e}")
    
    def generate_monthly_report(self):
        """Generate monthly trend report"""
        try:
            print("\n--- Monthly Report ---")
            report = self.report_generator.generate_monthly_report()
            print(report)
            
        except Exception as e:
            print(f"Error generating monthly report: {e}")
            self.logger.log_event(f"Error generating monthly report: {e}")
    
    def view_problem_records(self):
        """View problem records"""
        try:
            problems = self.ticket_manager.get_problem_records()
            if not problems:
                print("No problem records found.")
                return
                
            print("\n--- Problem Records ---")
            for problem in problems:
                print(f"\nProblem ID: {problem.problem_id}")
                print(f"Issue Type: {problem.issue_type}")
                print(f"Occurrence Count: {problem.occurrence_count}")
                print(f"Status: {problem.status}")
                print(f"Created: {problem.created_date}")
                print("-" * 40)
                
        except Exception as e:
            print(f"Error viewing problem records: {e}")
            self.logger.log_event(f"Error viewing problem records: {e}")

if __name__ == "__main__":
    app = ITServiceDesk()
    app.run()
