#!/usr/bin/env python3
"""
System Monitoring Module
Monitors CPU, RAM, and Disk usage and creates alerts
"""

import psutil
import platform
import os
from datetime import datetime
from typing import Dict, List, Tuple
from .tickets import TicketManager, IncidentTicket
from .utils import Logger, ConfigManager

class SystemMonitor:
    """System health monitoring class"""
    
    def __init__(self, ticket_manager: TicketManager = None):
        self.ticket_manager = ticket_manager
        self.logger = Logger()
        self.config = ConfigManager()
        
        # Get system thresholds from config
        self.cpu_threshold = self.config.get('system_thresholds.cpu_percent', 90)
        self.memory_threshold = self.config.get('system_thresholds.memory_percent', 95)
        self.disk_threshold = self.config.get('system_thresholds.disk_percent', 10)
    
    def get_cpu_usage(self) -> float:
        """Get current CPU usage percentage"""
        try:
            return psutil.cpu_percent(interval=1)
        except Exception as e:
            self.logger.log_error(f"Error getting CPU usage: {e}")
            return 0.0
    
    def get_memory_usage(self) -> Dict[str, float]:
        """Get memory usage information"""
        try:
            memory = psutil.virtual_memory()
            return {
                'percent': memory.percent,
                'used_gb': memory.used / (1024**3),
                'available_gb': memory.available / (1024**3),
                'total_gb': memory.total / (1024**3)
            }
        except Exception as e:
            self.logger.log_error(f"Error getting memory usage: {e}")
            return {'percent': 0.0, 'used_gb': 0.0, 'available_gb': 0.0, 'total_gb': 0.0}
    
    def get_disk_usage(self) -> Dict[str, float]:
        """Get disk usage information"""
        try:
            disk = psutil.disk_usage('/')
            return {
                'percent': (disk.used / disk.total) * 100,
                'free_percent': (disk.free / disk.total) * 100,
                'used_gb': disk.used / (1024**3),
                'free_gb': disk.free / (1024**3),
                'total_gb': disk.total / (1024**3)
            }
        except Exception as e:
            self.logger.log_error(f"Error getting disk usage: {e}")
            return {'percent': 0.0, 'free_percent': 100.0, 'used_gb': 0.0, 'free_gb': 0.0, 'total_gb': 0.0}
    
    def get_system_info(self) -> Dict[str, str]:
        """Get basic system information"""
        try:
            return {
                'platform': platform.system(),
                'platform_release': platform.release(),
                'platform_version': platform.version(),
                'architecture': platform.machine(),
                'hostname': platform.node(),
                'processor': platform.processor()
            }
        except Exception as e:
            self.logger.log_error(f"Error getting system info: {e}")
            return {}
    
    def check_cpu_threshold(self) -> Tuple[bool, float]:
        """Check if CPU usage exceeds threshold"""
        cpu_usage = self.get_cpu_usage()
        return cpu_usage > self.cpu_threshold, cpu_usage
    
    def check_memory_threshold(self) -> Tuple[bool, Dict[str, float]]:
        """Check if memory usage exceeds threshold"""
        memory_info = self.get_memory_usage()
        return memory_info['percent'] > self.memory_threshold, memory_info
    
    def check_disk_threshold(self) -> Tuple[bool, Dict[str, float]]:
        """Check if disk free space is below threshold"""
        disk_info = self.get_disk_usage()
        return disk_info['free_percent'] < self.disk_threshold, disk_info
    
    def check_system_health(self) -> Dict[str, any]:
        """Perform complete system health check"""
        print("Performing system health check...")
        
        # Get current metrics
        cpu_usage = self.get_cpu_usage()
        memory_info = self.get_memory_usage()
        disk_info = self.get_disk_usage()
        network_info = self.get_network_info()
        system_info = self.get_system_info()
        
        # Check thresholds
        cpu_alert, cpu_value = self.check_cpu_threshold()
        memory_alert, memory_value = self.check_memory_threshold()
        disk_alert, disk_value = self.check_disk_threshold()
        
        # Display results
        print(f"\n--- System Health Report ---")
        print(f"CPU Usage: {cpu_usage:.1f}% {'(ALERT!)' if cpu_alert else ''}")
        print(f"Memory Usage: {memory_info['percent']:.1f}% {'(ALERT!)' if memory_alert else ''}")
        print(f"  Used: {memory_info['used_gb']:.1f} GB / {memory_info['total_gb']:.1f} GB")
        print(f"  Available: {memory_info['available_gb']:.1f} GB")
        print(f"Disk Usage: {disk_info['percent']:.1f}% {'(ALERT!)' if disk_alert else ''}")
        print(f"  Used: {disk_info['used_gb']:.1f} GB / {disk_info['total_gb']:.1f} GB")
        print(f"  Free: {disk_info['free_gb']:.1f} GB ({disk_info['free_percent']:.1f}%)")
        
        # Display network information
        print(f"\n--- Network Information ---")
        if network_info:
            print(f"Total Bytes Sent: {network_info.get('total_bytes_sent', 0) / (1024**3):.2f} GB")
            print(f"Total Bytes Received: {network_info.get('total_bytes_recv', 0) / (1024**3):.2f} GB")
            print(f"Packets Sent: {network_info.get('total_packets_sent', 0):,}")
            print(f"Packets Received: {network_info.get('total_packets_recv', 0):,}")
            print(f"Active Interfaces: {len(network_info.get('interfaces', []))}")
        else:
            print("Network information not available")
        
        print(f"\n--- System Information ---")
        print(f"Platform: {system_info.get('platform', 'Unknown')}")
        print(f"Hostname: {system_info.get('hostname', 'Unknown')}")
        print(f"Architecture: {system_info.get('architecture', 'Unknown')}")
        
        # Create alerts if thresholds exceeded
        alerts_created = []
        
        if cpu_alert:
            alert_msg = f"CPU usage ({cpu_usage:.1f}%) exceeds threshold ({self.cpu_threshold}%)"
            print(f"\nALERT: {alert_msg}")
            self.logger.log_event(alert_msg)
            
            if self.ticket_manager:
                ticket = self._create_system_alert_ticket(
                    "High CPU Usage", 
                    f"CPU usage is {cpu_usage:.1f}%, exceeding the threshold of {self.cpu_threshold}%",
                    "P1"
                )
                alerts_created.append(ticket.ticket_id)
        
        if memory_alert:
            alert_msg = f"Memory usage ({memory_info['percent']:.1f}%) exceeds threshold ({self.memory_threshold}%)"
            print(f"\nALERT: {alert_msg}")
            self.logger.log_event(alert_msg)
            
            if self.ticket_manager:
                ticket = self._create_system_alert_ticket(
                    "High Memory Usage", 
                    f"Memory usage is {memory_info['percent']:.1f}%, exceeding the threshold of {self.memory_threshold}%",
                    "P1"
                )
                alerts_created.append(ticket.ticket_id)
        
        if disk_alert:
            alert_msg = f"Disk free space ({disk_info['free_percent']:.1f}%) below threshold ({self.disk_threshold}%)"
            print(f"\nALERT: {alert_msg}")
            self.logger.log_event(alert_msg)
            
            if self.ticket_manager:
                ticket = self._create_system_alert_ticket(
                    "Low Disk Space", 
                    f"Disk free space is {disk_info['free_percent']:.1f}%, below the threshold of {self.disk_threshold}%",
                    "P2"
                )
                alerts_created.append(ticket.ticket_id)
        
        if alerts_created:
            print(f"\nSystem alert tickets created: {', '.join(alerts_created)}")
        else:
            print("\nAll system metrics are within normal thresholds.")
        
        # Log the health check
        self.logger.log_event(f"System health check completed - CPU: {cpu_usage:.1f}%, Memory: {memory_info['percent']:.1f}%, Disk: {disk_info['free_percent']:.1f}% free")
        
        return {
            'cpu_usage': cpu_usage,
            'memory_info': memory_info,
            'disk_info': disk_info,
            'network_info': network_info,
            'system_info': system_info,
            'cpu_alert': cpu_alert,
            'memory_alert': memory_alert,
            'disk_alert': disk_alert,
            'alerts_created': alerts_created
        }
    
    def _create_system_alert_ticket(self, issue_type: str, description: str, priority: str) -> IncidentTicket:
        """Create a system alert ticket"""
        ticket = self.ticket_manager.create_ticket(
            employee_name="System Monitor",
            department="IT",
            issue_description=description,
            category=issue_type
        )
        
        self.logger.log_event(f"System alert ticket created: {ticket.ticket_id} for {issue_type}")
        return ticket
    
    def get_process_info(self, limit: int = 10) -> List[Dict]:
        """Get information about top processes by CPU and memory usage"""
        try:
            processes = []
            
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'memory_info']):
                try:
                    proc_info = proc.info
                    processes.append({
                        'pid': proc_info['pid'],
                        'name': proc_info['name'],
                        'cpu_percent': proc_info['cpu_percent'] or 0,
                        'memory_percent': proc_info['memory_percent'] or 0,
                        'memory_mb': (proc_info['memory_info'].rss / (1024 * 1024)) if proc_info['memory_info'] else 0
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
            
            # Sort by CPU usage and get top processes
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            top_cpu = processes[:limit]
            
            # Sort by memory usage and get top processes
            processes.sort(key=lambda x: x['memory_percent'], reverse=True)
            top_memory = processes[:limit]
            
            return {
                'top_cpu': top_cpu,
                'top_memory': top_memory
            }
            
        except Exception as e:
            self.logger.log_error(f"Error getting process info: {e}")
            return {'top_cpu': [], 'top_memory': []}
    
    def display_top_processes(self):
        """Display top processes by CPU and memory usage"""
        print("\n--- Top Processes ---")
        process_info = self.get_process_info()
        
        print(f"\nTop 10 Processes by CPU Usage:")
        print(f"{'PID':<8} {'Name':<20} {'CPU%':<8} {'Memory%':<10} {'Memory(MB)':<12}")
        print("-" * 60)
        
        for proc in process_info['top_cpu']:
            print(f"{proc['pid']:<8} {proc['name'][:18]:<20} {proc['cpu_percent']:<8.1f} {proc['memory_percent']:<10.1f} {proc['memory_mb']:<12.1f}")
        
        print(f"\nTop 10 Processes by Memory Usage:")
        print(f"{'PID':<8} {'Name':<20} {'CPU%':<8} {'Memory%':<10} {'Memory(MB)':<12}")
        print("-" * 60)
        
        for proc in process_info['top_memory']:
            print(f"{proc['pid']:<8} {proc['name'][:18]:<20} {proc['cpu_percent']:<8.1f} {proc['memory_percent']:<10.1f} {proc['memory_mb']:<12.1f}")
    
    def get_network_info(self) -> Dict[str, any]:
        """Get network interface information"""
        try:
            net_io = psutil.net_io_counters()
            net_interfaces = psutil.net_if_addrs()
            net_stats = psutil.net_if_stats()
            
            return {
                'total_bytes_sent': net_io.bytes_sent,
                'total_bytes_recv': net_io.bytes_recv,
                'total_packets_sent': net_io.packets_sent,
                'total_packets_recv': net_io.packets_recv,
                'interfaces': list(net_interfaces.keys()),
                'interface_stats': {name: {
                    'isup': stats.isup,
                    'duplex': stats.duplex,
                    'speed': stats.speed,
                    'mtu': stats.mtu
                } for name, stats in net_stats.items()}
            }
        except Exception as e:
            self.logger.log_error(f"Error getting network info: {e}")
            return {}
    
    def get_boot_time(self) -> str:
        """Get system boot time"""
        try:
            boot_time = psutil.boot_time()
            return datetime.fromtimestamp(boot_time).strftime("%Y-%m-%d %H:%M:%S")
        except Exception as e:
            self.logger.log_error(f"Error getting boot time: {e}")
            return "Unknown"
    
    def continuous_monitoring(self, interval: int = 60):
        """Continuous monitoring mode (not recommended for production without proper handling)"""
        print(f"Starting continuous monitoring (checking every {interval} seconds)...")
        print("Press Ctrl+C to stop monitoring.")
        
        try:
            while True:
                print(f"\n{'='*50}")
                print(f"Monitoring check at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"{'='*50}")
                
                self.check_system_health()
                
                import time
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped by user.")
            self.logger.log_event("Continuous monitoring stopped by user")
        except Exception as e:
            print(f"Error in continuous monitoring: {e}")
            self.logger.log_error(f"Error in continuous monitoring: {e}")

class PerformanceAnalyzer:
    """Analyzes system performance trends"""
    
    def __init__(self):
        self.logger = Logger()
        self.performance_history = []
    
    def record_performance(self, cpu_usage: float, memory_usage: float, disk_usage: float):
        """Record current performance metrics"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.performance_history.append({
            'timestamp': timestamp,
            'cpu_usage': cpu_usage,
            'memory_usage': memory_usage,
            'disk_usage': disk_usage
        })
        
        # Keep only last 100 records
        if len(self.performance_history) > 100:
            self.performance_history.pop(0)
    
    def get_performance_summary(self) -> Dict[str, any]:
        """Get performance summary statistics"""
        if not self.performance_history:
            return {}
        
        cpu_values = [record['cpu_usage'] for record in self.performance_history]
        memory_values = [record['memory_usage'] for record in self.performance_history]
        disk_values = [record['disk_usage'] for record in self.performance_history]
        
        return {
            'cpu': {
                'avg': sum(cpu_values) / len(cpu_values),
                'max': max(cpu_values),
                'min': min(cpu_values)
            },
            'memory': {
                'avg': sum(memory_values) / len(memory_values),
                'max': max(memory_values),
                'min': min(memory_values)
            },
            'disk': {
                'avg': sum(disk_values) / len(disk_values),
                'max': max(disk_values),
                'min': min(disk_values)
            },
            'sample_count': len(self.performance_history)
        }
    
    def detect_anomalies(self) -> List[Dict]:
        """Detect performance anomalies"""
        anomalies = []
        
        if len(self.performance_history) < 10:
            return anomalies
        
        summary = self.get_performance_summary()
        
        # Check for recent spikes
        recent_records = self.performance_history[-5:]
        
        for record in recent_records:
            if record['cpu_usage'] > summary['cpu']['avg'] * 1.5:
                anomalies.append({
                    'type': 'CPU Spike',
                    'timestamp': record['timestamp'],
                    'value': record['cpu_usage'],
                    'threshold': summary['cpu']['avg'] * 1.5
                })
            
            if record['memory_usage'] > summary['memory']['avg'] * 1.5:
                anomalies.append({
                    'type': 'Memory Spike',
                    'timestamp': record['timestamp'],
                    'value': record['memory_usage'],
                    'threshold': summary['memory']['avg'] * 1.5
                })
        
        return anomalies
