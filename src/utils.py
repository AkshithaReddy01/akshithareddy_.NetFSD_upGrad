#!/usr/bin/env python3
"""
Utility functions for file handling and logging
"""

import json
import csv
import os
import re
from datetime import datetime
from typing import List, Dict, Any

class Logger:
    """Handles application logging"""
    
    def __init__(self, log_file: str = "logs/app.log"):
        self.log_file = log_file
        self._ensure_log_directory()
    
    def _ensure_log_directory(self):
        """Ensure log directory exists"""
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
    
    def log_event(self, message: str):
        """Log an event with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        try:
            with open(self.log_file, 'a', encoding='utf-8') as file:
                file.write(log_entry)
        except Exception as e:
            print(f"Error writing to log file: {e}")
    
    def log_error(self, error: str, context: str = ""):
        """Log an error with context"""
        message = f"ERROR: {error}"
        if context:
            message += f" (Context: {context})"
        self.log_event(message)
    
    def log_sla_breach(self, ticket_id: str):
        """Log SLA breach"""
        self.log_event(f"SLA BREACHED: {ticket_id}")
    
    def log_escalation(self, ticket_id: str):
        """Log ticket escalation"""
        self.log_event(f"ESCALATION: {ticket_id}")
    
    def get_logs(self, limit: int = 100) -> List[str]:
        """Get recent log entries"""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as file:
                logs = file.readlines()
                return logs[-limit:] if logs else []
        except FileNotFoundError:
            return []
        except Exception as e:
            print(f"Error reading log file: {e}")
            return []

class FileManager:
    """Handles file operations for tickets and data persistence"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.tickets_file = os.path.join(data_dir, "tickets.json")
        self.problems_file = os.path.join(data_dir, "problems.json")
        self.backup_file = os.path.join(data_dir, "backup.csv")
        self._ensure_data_directory()
    
    def _ensure_data_directory(self):
        """Ensure data directory exists"""
        os.makedirs(self.data_dir, exist_ok=True)
    
    def save_tickets(self, tickets_data: List[Dict]):
        """Save tickets to JSON file"""
        try:
            with open(self.tickets_file, 'w', encoding='utf-8') as file:
                json.dump(tickets_data, file, indent=2, ensure_ascii=False)
        except Exception as e:
            raise Exception(f"Error saving tickets: {e}")
    
    def load_tickets(self) -> List[Dict]:
        """Load tickets from JSON file"""
        try:
            with open(self.tickets_file, 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            return []
        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing tickets file: {e}")
        except Exception as e:
            raise Exception(f"Error loading tickets: {e}")
    
    def save_problem_records(self, problems_data: List[Dict]):
        """Save problem records to JSON file"""
        try:
            with open(self.problems_file, 'w', encoding='utf-8') as file:
                json.dump(problems_data, file, indent=2, ensure_ascii=False)
        except Exception as e:
            raise Exception(f"Error saving problem records: {e}")
    
    def load_problem_records(self) -> List[Dict]:
        """Load problem records from JSON file"""
        try:
            with open(self.problems_file, 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            return []
        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing problem records file: {e}")
        except Exception as e:
            raise Exception(f"Error loading problem records: {e}")
    
    def save_change_requests(self, changes_data: List[Dict]):
        """Save change requests to JSON file"""
        try:
            change_requests_file = os.path.join(self.data_dir, "change_requests.json")
            with open(change_requests_file, 'w', encoding='utf-8') as file:
                json.dump(changes_data, file, indent=2, ensure_ascii=False)
        except Exception as e:
            raise Exception(f"Error saving change requests: {e}")
    
    def load_change_requests(self) -> List[Dict]:
        """Load change requests from JSON file"""
        try:
            change_requests_file = os.path.join(self.data_dir, "change_requests.json")
            with open(change_requests_file, 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            return []
        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing change requests file: {e}")
        except Exception as e:
            raise Exception(f"Error loading change requests: {e}")
    
    def create_backup(self, tickets_data: List[Dict]):
        """Create CSV backup of tickets"""
        try:
            if not tickets_data:
                return
            
            # Define CSV headers
            headers = [
                'ticket_id', 'employee_name', 'department', 'issue_description',
                'category', 'priority', 'status', 'created_date', 'resolution_date',
                'sla_deadline', 'ticket_type'
            ]
            
            with open(self.backup_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=headers)
                writer.writeheader()
                
                for ticket in tickets_data:
                    # Create row with only fields that exist in headers
                    row = {header: ticket.get(header, '') for header in headers}
                    writer.writerow(row)
                    
        except Exception as e:
            raise Exception(f"Error creating backup: {e}")
    
    def export_tickets_to_csv(self, tickets_data: List[Dict], filename: str):
        """Export tickets to specific CSV file"""
        try:
            filepath = os.path.join(self.data_dir, filename)
            self.create_backup(tickets_data)
            
            # Rename backup file to requested filename
            if os.path.exists(self.backup_file):
                os.rename(self.backup_file, filepath)
                
        except Exception as e:
            raise Exception(f"Error exporting tickets to CSV: {e}")
    
    def get_file_info(self) -> Dict[str, Any]:
        """Get information about data files"""
        info = {}
        
        files_to_check = [
            ('tickets.json', self.tickets_file),
            ('problems.json', self.problems_file),
            ('backup.csv', self.backup_file),
            ('app.log', os.path.join("logs", "app.log"))
        ]
        
        for name, path in files_to_check:
            if os.path.exists(path):
                stat = os.stat(path)
                info[name] = {
                    'exists': True,
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                }
            else:
                info[name] = {'exists': False}
        
        return info

class InputValidator:
    """Validates user input"""
    
    @staticmethod
    def validate_employee_name(name: str) -> bool:
        """Validate employee name"""
        if not name or not name.strip():
            return False
        return len(name.strip()) >= 2
    
    @staticmethod
    def validate_department(department: str) -> bool:
        """Validate department name"""
        if not department or not department.strip():
            return False
        valid_departments = ['IT', 'HR', 'Finance', 'Operations', 'Sales', 'Marketing', 'Admin']
        dept = department.strip().lower()
        return any(valid_dept.lower() == dept for valid_dept in valid_departments)
    
    @staticmethod
    def validate_issue_description(description: str) -> bool:
        """Validate issue description"""
        if not description or not description.strip():
            return False
        return len(description.strip()) >= 10
    
    @staticmethod
    def validate_category(category: str) -> bool:
        """Validate issue category"""
        if not category or not category.strip():
            return False
        valid_categories = [
            'Server', 'Internet', 'Laptop', 'Password', 'Printer', 
            'Application', 'Outlook', 'Disk Space', 'CPU', 'Email'
        ]
        cat = category.strip().lower()
        return any(valid_cat.lower() == cat for valid_cat in valid_categories)
    
    @staticmethod
    def validate_ticket_id(ticket_id: str) -> bool:
        """Validate ticket ID format using regex"""
        if not ticket_id or not ticket_id.strip():
            return False
        
        # Regex pattern: TICKET- followed by 4 hexadecimal characters
        pattern = r'^TICKET-[A-F0-9]{4}$'
        return bool(re.match(pattern, ticket_id.upper()))
    
    @staticmethod
    def validate_status(status: str) -> bool:
        """Validate ticket status"""
        valid_statuses = ['Open', 'In Progress', 'Closed']
        return status in valid_statuses

class DebugHelper:
    """Debugging utilities"""
    
    @staticmethod
    def print_variables(**kwargs):
        """Print variable values for debugging"""
        print("\n--- DEBUG: Variable Values ---")
        for name, value in kwargs.items():
            print(f"{name}: {value} ({type(value).__name__})")
        print("--- END DEBUG ---\n")
    
    @staticmethod
    def trace_function_call(func_name: str, args: tuple = (), kwargs: dict = None):
        """Trace function calls for debugging"""
        kwargs = kwargs or {}
        print(f"\n--- DEBUG: Function Call ---")
        print(f"Function: {func_name}")
        print(f"Args: {args}")
        print(f"Kwargs: {kwargs}")
        print("--- END TRACE ---\n")
    
    @staticmethod
    def log_error_with_context(error: Exception, context: str, logger: Logger):
        """Log error with detailed context"""
        error_msg = f"{type(error).__name__}: {str(error)}"
        logger.log_error(error_msg, context)
        
        # Also print for immediate visibility
        print(f"\nDEBUG - Error Details:")
        print(f"Type: {type(error).__name__}")
        print(f"Message: {str(error)}")
        print(f"Context: {context}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    @staticmethod
    def breakpoint(message: str = ""):
        """Simple breakpoint for debugging"""
        print(f"\n*** BREAKPOINT: {message} ***")
        input("Press Enter to continue...")
        print("*** Continuing execution ***\n")

class ConfigManager:
    """Manages application configuration"""
    
    def __init__(self, config_file: str = "data/config.json"):
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """Load configuration from file"""
        default_config = {
            'sla_hours': {
                'P1': 1,
                'P2': 4,
                'P3': 8,
                'P4': 24
            },
            'escalation_hours': {
                'P1': 0.5,
                'P2': 2,
                'P3': 6,
                'P4': 18
            },
            'system_thresholds': {
                'cpu_percent': 90,
                'memory_percent': 95,
                'disk_percent': 10
            },
            'problem_threshold': 5,
            'backup_interval_hours': 24,
            'log_retention_days': 30
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as file:
                    loaded_config = json.load(file)
                    # Merge with defaults
                    default_config.update(loaded_config)
            else:
                self._save_config(default_config)
        except Exception as e:
            print(f"Error loading config, using defaults: {e}")
        
        return default_config
    
    def _save_config(self, config: Dict):
        """Save configuration to file"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as file:
                json.dump(config, file, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value):
        """Set configuration value"""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        self._save_config(self.config)
