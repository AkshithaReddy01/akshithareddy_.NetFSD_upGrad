#!/usr/bin/env python3
"""
Logger Module - Comprehensive logging system with different log levels
Implements INFO, WARNING, ERROR, CRITICAL logging levels
"""

import logging
import os
from datetime import datetime
from enum import Enum
from typing import Optional

class LogLevel(Enum):
    """Log level enumeration"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class CustomLogger:
    """Custom logger class with multiple log levels and file handling"""
    
    def __init__(self, log_file: str = "logs/app.log", log_level: LogLevel = LogLevel.INFO):
        self.log_file = log_file
        self.log_level = log_level
        self._ensure_log_directory()
        self._setup_logger()
        
    def _ensure_log_directory(self):
        """Ensure log directory exists"""
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
    
    def _setup_logger(self):
        """Setup Python logging configuration"""
        # Create logger
        self.logger = logging.getLogger('ITServiceDesk')
        self.logger.setLevel(getattr(logging, self.log_level.value))
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Create file handler
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(getattr(logging, self.log_level.value))
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING)  # Only show warnings and errors on console
        
        # Create formatter
        formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Add formatter to handlers
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def debug(self, message: str):
        """Log debug message"""
        if self.log_level.value in ["DEBUG"]:
            self.logger.debug(message)
    
    def info(self, message: str):
        """Log info message"""
        if self.log_level.value in ["DEBUG", "INFO"]:
            self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message"""
        self.logger.error(message)
    
    def critical(self, message: str):
        """Log critical message"""
        self.logger.critical(message)
    
    def log_ticket_event(self, ticket_id: str, event: str, details: str = ""):
        """Log ticket-related events"""
        message = f"Ticket {ticket_id}: {event}"
        if details:
            message += f" - {details}"
        self.info(message)
    
    def log_sla_event(self, ticket_id: str, event: str, details: str = ""):
        """Log SLA-related events"""
        message = f"SLA: {ticket_id} - {event}"
        if details:
            message += f" - {details}"
        
        if "BREACH" in event:
            self.warning(message)
        elif "ESCALATION" in event:
            self.warning(message)
        else:
            self.info(message)
    
    def log_monitoring_event(self, event: str, details: str = ""):
        """Log system monitoring events"""
        message = f"MONITOR: {event}"
        if details:
            message += f" - {details}"
        
        if "ALERT" in event or "THRESHOLD" in event:
            self.warning(message)
        else:
            self.info(message)
    
    def log_change_event(self, change_id: str, event: str, details: str = ""):
        """Log change management events"""
        message = f"Change {change_id}: {event}"
        if details:
            message += f" - {details}"
        
        if "EMERGENCY" in event or "FAILED" in event:
            self.warning(message)
        else:
            self.info(message)
    
    def log_error_with_context(self, error: Exception, context: str, user_action: str = ""):
        """Log error with detailed context"""
        error_msg = f"{type(error).__name__}: {str(error)}"
        full_context = f"Context: {context}"
        if user_action:
            full_context += f" | User Action: {user_action}"
        
        self.error(f"{error_msg} | {full_context}")
    
    def get_recent_logs(self, lines: int = 50, level: Optional[LogLevel] = None) -> list:
        """Get recent log entries"""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as file:
                all_logs = file.readlines()
                
            if level:
                # Filter by log level
                filtered_logs = []
                for log in all_logs:
                    if level.value in log:
                        filtered_logs.append(log)
                return filtered_logs[-lines:] if filtered_logs else []
            
            return all_logs[-lines:] if all_logs else []
            
        except FileNotFoundError:
            return []
        except Exception as e:
            self.error(f"Error reading logs: {e}")
            return []
    
    def clear_logs(self):
        """Clear log file"""
        try:
            with open(self.log_file, 'w', encoding='utf-8') as file:
                file.write("")
            self.info("Log file cleared")
        except Exception as e:
            self.error(f"Error clearing logs: {e}")
    
    def get_log_statistics(self) -> dict:
        """Get log statistics"""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as file:
                logs = file.readlines()
            
            stats = {
                'total_entries': len(logs),
                'DEBUG': 0,
                'INFO': 0,
                'WARNING': 0,
                'ERROR': 0,
                'CRITICAL': 0
            }
            
            for log in logs:
                for level in LogLevel:
                    if level.value in log:
                        stats[level.value] += 1
                        break
            
            return stats
            
        except FileNotFoundError:
            return {'total_entries': 0}
        except Exception as e:
            self.error(f"Error getting log statistics: {e}")
            return {'total_entries': 0}

# Singleton logger instance
_logger_instance = None

def get_logger(log_file: str = "logs/app.log", log_level: LogLevel = LogLevel.INFO) -> CustomLogger:
    """Get singleton logger instance"""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = CustomLogger(log_file, log_level)
    return _logger_instance

# Decorator for automatic logging
def log_function_call(level: LogLevel = LogLevel.INFO):
    """Decorator to automatically log function calls"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger = get_logger()
            func_name = func.__name__
            
            # Log function entry
            logger.log(f"FUNCTION_CALL", f"Entering {func_name}")
            
            try:
                result = func(*args, **kwargs)
                logger.log(f"FUNCTION_CALL", f"Successfully completed {func_name}")
                return result
            except Exception as e:
                logger.log_error_with_context(e, f"Error in {func_name}")
                raise
        
        return wrapper
    return decorator

# Context manager for logging operations
class LogContext:
    """Context manager for logging operations with timing"""
    
    def __init__(self, operation: str, level: LogLevel = LogLevel.INFO):
        self.operation = operation
        self.level = level
        self.logger = get_logger()
        self.start_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        self.logger.log(f"OPERATION_START", f"Starting {self.operation}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = datetime.now() - self.start_time
        
        if exc_type is None:
            self.logger.log(f"OPERATION_COMPLETE", 
                          f"Completed {self.operation} in {duration.total_seconds():.2f}s")
        else:
            self.logger.log_error_with_context(
                exc_val, f"Failed {self.operation} after {duration.total_seconds():.2f}s"
            )
        return False  # Don't suppress exceptions

# Iterator for log entries
class LogIterator:
    """Iterator for log entries"""
    
    def __init__(self, log_file: str = "logs/app.log", level_filter: Optional[LogLevel] = None):
        self.log_file = log_file
        self.level_filter = level_filter
        self._load_logs()
    
    def _load_logs(self):
        """Load logs from file"""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as file:
                self.logs = file.readlines()
        except FileNotFoundError:
            self.logs = []
        
        self.current_index = 0
    
    def __iter__(self):
        return self
    
    def __next__(self):
        while self.current_index < len(self.logs):
            log_entry = self.logs[self.current_index].strip()
            self.current_index += 1
            
            if self.level_filter is None or self.level_filter.value in log_entry:
                return log_entry
        
        raise StopIteration
    
    def reset(self):
        """Reset iterator to beginning"""
        self.current_index = 0

# Generator for filtered log entries
def log_generator(log_file: str = "logs/app.log", level_filter: Optional[LogLevel] = None):
    """Generator for log entries"""
    try:
        with open(log_file, 'r', encoding='utf-8') as file:
            for line in file:
                log_entry = line.strip()
                if level_filter is None or level_filter.value in log_entry:
                    yield log_entry
    except FileNotFoundError:
        return

# Map and filter operations for log analysis
def analyze_logs(log_file: str = "logs/app.log") -> dict:
    """Analyze logs using map/filter/reduce operations"""
    try:
        with open(log_file, 'r', encoding='utf-8') as file:
            logs = [line.strip() for line in file if line.strip()]
        
        # Filter out non-log entries
        log_entries = list(filter(lambda x: '[' in x and ']' in x, logs))
        
        # Map to extract log levels
        log_levels = list(map(lambda x: x.split(']')[1].split(':')[0].strip(), log_entries))
        
        # Count occurrences
        level_counts = {}
        for level in log_levels:
            level_counts[level] = level_counts.get(level, 0) + 1
        
        # Find most common level
        most_common_level = max(level_counts.items(), key=lambda x: x[1]) if level_counts else ("INFO", 0)
        
        return {
            'total_entries': len(log_entries),
            'level_counts': level_counts,
            'most_common_level': most_common_level,
            'error_rate': (level_counts.get('ERROR', 0) + level_counts.get('CRITICAL', 0)) / len(log_entries) * 100 if log_entries else 0
        }
        
    except FileNotFoundError:
        return {'total_entries': 0}
    except Exception as e:
        return {'error': str(e)}
