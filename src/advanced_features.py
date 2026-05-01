#!/usr/bin/env python3
"""
Advanced Python Features Module
Demonstrates iterators, generators, decorators, and other advanced concepts
"""

import time
from functools import wraps
from typing import Iterator, Generator, List, Any, Callable
from datetime import datetime

# Decorators
def timing_decorator(func: Callable) -> Callable:
    """Decorator to measure function execution time"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"[TIMING] {func.__name__} executed in {end_time - start_time:.4f} seconds")
        return result
    return wrapper

def log_execution_decorator(func: Callable) -> Callable:
    """Decorator to log function execution"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] Executing {func.__name__} with args={args}, kwargs={kwargs}")
        try:
            result = func(*args, **kwargs)
            print(f"[LOG] {func.__name__} completed successfully")
            return result
        except Exception as e:
            print(f"[LOG] {func.__name__} failed with error: {e}")
            raise
    return wrapper

def cache_results_decorator(func: Callable) -> Callable:
    """Decorator to cache function results"""
    cache = {}
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Create a cache key from arguments
        key = str(args) + str(sorted(kwargs.items()))
        
        if key not in cache:
            cache[key] = func(*args, **kwargs)
            print(f"[CACHE] Caching result for {func.__name__}")
        else:
            print(f"[CACHE] Using cached result for {func.__name__}")
        
        return cache[key]
    
    # Add method to clear cache
    wrapper.clear_cache = lambda: cache.clear()
    return wrapper

def validate_input_decorator(*validators: Callable) -> Callable:
    """Decorator to validate function inputs"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Validate positional arguments
            for i, (arg, validator) in enumerate(zip(args, validators)):
                if not validator(arg):
                    raise ValueError(f"Argument {i} failed validation: {arg}")
            
            # Validate keyword arguments (if validator names match)
            for name, validator in validators.__dict__.items() if hasattr(validators, '__dict__') else []:
                if name in kwargs and not validator(kwargs[name]):
                    raise ValueError(f"Argument {name} failed validation: {kwargs[name]}")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

# Iterators
class TicketIterator:
    """Iterator for ticket collections"""
    
    def __init__(self, tickets: List[Any]):
        self.tickets = tickets
        self.index = 0
    
    def __iter__(self) -> Iterator[Any]:
        return self
    
    def __next__(self) -> Any:
        if self.index >= len(self.tickets):
            raise StopIteration
        ticket = self.tickets[self.index]
        self.index += 1
        return ticket
    
    def reset(self) -> None:
        """Reset iterator to beginning"""
        self.index = 0

class PriorityTicketIterator:
    """Iterator that yields tickets by priority"""
    
    def __init__(self, tickets: List[Any], priority: str):
        self.tickets = [t for t in tickets if t.priority == priority]
        self.index = 0
    
    def __iter__(self) -> Iterator[Any]:
        return self
    
    def __next__(self) -> Any:
        if self.index >= len(self.tickets):
            raise StopIteration
        ticket = self.tickets[self.index]
        self.index += 1
        return ticket

class DateRangeIterator:
    """Iterator for date ranges"""
    
    def __init__(self, start_date: datetime, end_date: datetime, days: int = 1):
        self.current_date = start_date
        self.end_date = end_date
        self.days = days
    
    def __iter__(self) -> Iterator[datetime]:
        return self
    
    def __next__(self) -> datetime:
        if self.current_date > self.end_date:
            raise StopIteration
        
        current = self.current_date
        self.current_date += timedelta(days=self.days)
        return current

# Generators
def ticket_generator(tickets: List[Any], priority_filter: str = None) -> Generator[Any, None, None]:
    """Generator that yields tickets, optionally filtered by priority"""
    for ticket in tickets:
        if priority_filter is None or ticket.priority == priority_filter:
            yield ticket

def performance_data_generator(monitor, duration_minutes: int = 5) -> Generator[dict, None, None]:
    """Generator that yields performance data over time"""
    start_time = time.time()
    end_time = start_time + (duration_minutes * 60)
    
    while time.time() < end_time:
        yield {
            'timestamp': datetime.now(),
            'cpu_usage': monitor.get_cpu_usage(),
            'memory_usage': monitor.get_memory_usage(),
            'disk_usage': monitor.get_disk_usage()
        }
        time.sleep(30)  # Wait 30 seconds between readings

def log_file_generator(log_file: str, level_filter: str = None) -> Generator[str, None, None]:
    """Generator that yields log entries, optionally filtered by level"""
    try:
        with open(log_file, 'r') as file:
            for line in file:
                if level_filter is None or level_filter in line:
                    yield line.strip()
    except FileNotFoundError:
        return

def fibonacci_generator(n: int) -> Generator[int, None, None]:
    """Generator that yields Fibonacci numbers"""
    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b

# Map, Filter, Reduce operations
def analyze_tickets_with_map_filter(tickets: List[Any]) -> dict:
    """Analyze tickets using map and filter operations"""
    
    # Map: Extract ticket priorities
    priorities = list(map(lambda t: t.priority, tickets))
    
    # Filter: Get only high priority tickets (P1, P2)
    high_priority_tickets = list(filter(lambda t: t.priority in ['P1', 'P2'], tickets))
    
    # Reduce-like operation: Count tickets by priority
    priority_counts = {}
    for priority in priorities:
        priority_counts[priority] = priority_counts.get(priority, 0) + 1
    
    return {
        'total_tickets': len(tickets),
        'priority_distribution': priority_counts,
        'high_priority_count': len(high_priority_tickets),
        'high_priority_percentage': (len(high_priority_tickets) / len(tickets) * 100) if tickets else 0
    }

def process_system_data_with_map_filter(data_points: List[dict]) -> dict:
    """Process system monitoring data using map and filter"""
    
    # Map: Extract CPU usage values
    cpu_values = list(map(lambda d: d['cpu_usage'], data_points))
    
    # Filter: Get readings where CPU > 80%
    high_cpu_readings = list(filter(lambda d: d['cpu_usage'] > 80, data_points))
    
    # Map: Extract timestamps from high CPU readings
    high_cpu_timestamps = list(map(lambda d: d['timestamp'], high_cpu_readings))
    
    # Calculate statistics
    avg_cpu = sum(cpu_values) / len(cpu_values) if cpu_values else 0
    max_cpu = max(cpu_values) if cpu_values else 0
    min_cpu = min(cpu_values) if cpu_values else 0
    
    return {
        'average_cpu': avg_cpu,
        'max_cpu': max_cpu,
        'min_cpu': min_cpu,
        'high_cpu_alerts': len(high_cpu_readings),
        'high_cpu_timestamps': high_cpu_timestamps
    }

# List comprehensions
def generate_ticket_summary(tickets: List[Any]) -> List[dict]:
    """Generate ticket summary using list comprehensions"""
    
    # List comprehension for basic summary
    summary = [
        {
            'id': t.ticket_id,
            'employee': t.employee_name,
            'priority': t.priority,
            'status': t.status,
            'days_open': (datetime.now() - datetime.strptime(t.created_date, "%Y-%m-%d %H:%M:%S")).days
        }
        for t in tickets
    ]
    
    # Nested list comprehension for priority breakdown
    priority_breakdown = {
        priority: [t for t in tickets if t.priority == priority]
        for priority in ['P1', 'P2', 'P3', 'P4']
    }
    
    return {
        'summary': summary,
        'priority_breakdown': priority_breakdown,
        'open_tickets': [t for t in tickets if t.status == 'Open'],
        'closed_tickets': [t for t in tickets if t.status == 'Closed'],
        'sla_breached': [t for t in tickets if t.is_sla_breached()]
    }

# Advanced string operations
def analyze_ticket_descriptions(tickets: List[Any]) -> dict:
    """Analyze ticket descriptions using advanced string operations"""
    
    descriptions = [t.issue_description for t in tickets]
    
    # String operations
    all_text = ' '.join(descriptions)
    word_count = len(all_text.split())
    char_count = len(all_text)
    
    # Find common words
    words = [word.lower().strip('.,!?') for word in all_text.split()]
    word_frequency = {}
    for word in words:
        word_frequency[word] = word_frequency.get(word, 0) + 1
    
    # Most common words
    common_words = sorted(word_frequency.items(), key=lambda x: x[1], reverse=True)[:5]
    
    return {
        'total_descriptions': len(descriptions),
        'total_words': word_count,
        'total_characters': char_count,
        'average_description_length': char_count / len(descriptions) if descriptions else 0,
        'most_common_words': common_words,
        'unique_words': len(set(words))
    }

# Context manager for performance monitoring
class PerformanceMonitor:
    """Context manager for monitoring performance"""
    
    def __init__(self, operation_name: str):
        self.operation_name = operation_name
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        print(f"[PERF] Starting {self.operation_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        print(f"[PERF] {self.operation_name} completed in {duration:.4f} seconds")
        return False

# Custom exception classes
class TicketNotFoundError(Exception):
    """Custom exception for ticket not found"""
    pass

class InvalidPriorityError(Exception):
    """Custom exception for invalid priority"""
    pass

class SLABreachError(Exception):
    """Custom exception for SLA breach"""
    pass

class SystemMonitoringError(Exception):
    """Custom exception for system monitoring errors"""
    pass

# Demonstration functions
@timing_decorator
@log_execution_decorator
def demonstrate_decorators():
    """Demonstrate decorator usage"""
    print("Demonstrating decorators...")
    time.sleep(0.1)  # Simulate work
    return "Decorator demonstration complete"

@cache_results_decorator
def expensive_calculation(n: int) -> int:
    """Simulate expensive calculation"""
    print(f"Performing expensive calculation for {n}...")
    time.sleep(0.1)  # Simulate expensive operation
    return n * n

def demonstrate_iterators(tickets: List[Any]):
    """Demonstrate iterator usage"""
    print("\n=== Demonstrating Iterators ===")
    
    # Basic ticket iterator
    ticket_iter = TicketIterator(tickets)
    print("First 3 tickets using iterator:")
    for i, ticket in enumerate(ticket_iter):
        if i >= 3:
            break
        print(f"  {ticket.ticket_id} - {ticket.employee_name}")
    
    # Priority iterator
    p1_iter = PriorityTicketIterator(tickets, "P1")
    print("\nP1 tickets using priority iterator:")
    for ticket in p1_iter:
        print(f"  {ticket.ticket_id} - {ticket.category}")

def demonstrate_generators(tickets: List[Any]):
    """Demonstrate generator usage"""
    print("\n=== Demonstrating Generators ===")
    
    # Ticket generator
    print("First 3 tickets using generator:")
    ticket_gen = ticket_generator(tickets)
    for i, ticket in enumerate(ticket_gen):
        if i >= 3:
            break
        print(f"  {ticket.ticket_id} - {ticket.employee_name}")
    
    # Fibonacci generator
    print("\nFirst 10 Fibonacci numbers:")
    fib_gen = fibonacci_generator(10)
    for num in fib_gen:
        print(f"  {num}", end=" ")
    print()

def demonstrate_map_filter_reduce(tickets: List[Any]):
    """Demonstrate map, filter, reduce operations"""
    print("\n=== Demonstrating Map/Filter/Reduce ===")
    
    analysis = analyze_tickets_with_map_filter(tickets)
    print(f"Total tickets: {analysis['total_tickets']}")
    print(f"High priority tickets: {analysis['high_priority_count']}")
    print(f"High priority percentage: {analysis['high_priority_percentage']:.1f}%")
    print(f"Priority distribution: {analysis['priority_distribution']}")

def demonstrate_list_comprehensions(tickets: List[Any]):
    """Demonstrate list comprehensions"""
    print("\n=== Demonstrating List Comprehensions ===")
    
    summary = generate_ticket_summary(tickets)
    print(f"Open tickets: {len(summary['open_tickets'])}")
    print(f"Closed tickets: {len(summary['closed_tickets'])}")
    print(f"SLA breached: {len(summary['sla_breached'])}")

def demonstrate_context_managers():
    """Demonstrate context managers"""
    print("\n=== Demonstrating Context Managers ===")
    
    with PerformanceMonitor("Test Operation"):
        time.sleep(0.05)
        print("  Performing work inside context manager")

def demonstrate_regex_patterns():
    """Demonstrate regex patterns"""
    print("\n=== Demonstrating Regex Patterns ===")
    
    import re
    
    test_ids = ["TICKET-1234", "TICKET-ABCD", "INVALID", "TICKET-123", "ticket-abcd"]
    
    pattern = r'^TICKET-[A-F0-9]{4}$'
    
    print("Testing ticket ID patterns:")
    for ticket_id in test_ids:
        match = re.match(pattern, ticket_id.upper())
        result = "Valid" if match else "Invalid"
        print(f"  {ticket_id}: {result}")

if __name__ == "__main__":
    print("=== ADVANCED PYTHON FEATURES DEMONSTRATION ===")
    
    # Demonstrate all features
    demonstrate_decorators()
    demonstrate_regex_patterns()
    demonstrate_context_managers()
    
    # Test cached function
    print("\n=== Testing Cached Function ===")
    result1 = expensive_calculation(5)
    result2 = expensive_calculation(5)  # Should use cache
    result3 = expensive_calculation(10)  # New calculation
    
    print(f"Results: {result1}, {result2}, {result3}")
    
    print("\n=== Advanced Python Features Demo Complete ===")
