#!/usr/bin/env python3
"""
Reports Module
Generates daily and monthly reports for IT Service Desk
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any
from collections import Counter, defaultdict
from .tickets import TicketManager, Ticket
from .utils import Logger, FileManager

class ReportGenerator:
    """Generates various types of reports"""
    
    def __init__(self, ticket_manager: TicketManager = None):
        self.ticket_manager = ticket_manager or TicketManager()
        self.logger = Logger()
        self.file_manager = FileManager()
    
    def generate_daily_report(self) -> str:
        """Generate daily summary report"""
        today = datetime.now().date()
        today_str = today.strftime("%Y-%m-%d")
        
        # Get all tickets
        all_tickets = self.ticket_manager.get_all_tickets()
        
        # Filter tickets created today
        today_tickets = [
            ticket for ticket in all_tickets 
            if datetime.strptime(ticket.created_date, "%Y-%m-%d %H:%M:%S").date() == today
        ]
        
        # Filter tickets closed today (regardless of creation date)
        closed_today_tickets = [
            ticket for ticket in all_tickets 
            if ticket.status == "Closed" and ticket.resolution_date
            and datetime.strptime(ticket.resolution_date, "%Y-%m-%d %H:%M:%S").date() == today
        ]
        
        # Calculate statistics
        total_tickets = len(today_tickets)
        open_tickets = len([t for t in today_tickets if t.status != "Closed"])
        closed_tickets = len(closed_today_tickets)  # Use tickets closed today
        high_priority_tickets = len([t for t in today_tickets if t.priority in ["P1", "P2"]])
        sla_breached_tickets = len([t for t in today_tickets if t.is_sla_breached()])
        
        # Priority breakdown
        priority_stats = Counter([t.priority for t in today_tickets])
        
        # Department breakdown
        department_stats = Counter([t.department for t in today_tickets])
        
        # Category breakdown
        category_stats = Counter([t.category for t in today_tickets])
        
        # Resolution times for tickets closed today
        resolution_times = []
        
        for ticket in closed_today_tickets:
            created_time = datetime.strptime(ticket.created_date, "%Y-%m-%d %H:%M:%S")
            resolution_time = datetime.strptime(ticket.resolution_date, "%Y-%m-%d %H:%M:%S")
            resolution_hours = (resolution_time - created_time).total_seconds() / 3600
            resolution_times.append(resolution_hours)
        
        avg_resolution_time = sum(resolution_times) / len(resolution_times) if resolution_times else 0
        
        # Generate report
        report = f"""
{'='*60}
DAILY IT SERVICE DESK REPORT
Date: {today_str}
{'='*60}

SUMMARY STATISTICS
------------------
Total Tickets Raised: {total_tickets}
Open Tickets: {open_tickets}
Closed Tickets: {closed_tickets}
High Priority Tickets: {high_priority_tickets}
SLA Breached Tickets: {sla_breached_tickets}

PRIORITY BREAKDOWN
------------------
P1 (Critical): {priority_stats.get('P1', 0)}
P2 (High): {priority_stats.get('P2', 0)}
P3 (Medium): {priority_stats.get('P3', 0)}
P4 (Low): {priority_stats.get('P4', 0)}

DEPARTMENT BREAKDOWN
-------------------"""
        
        for dept, count in department_stats.most_common():
            report += f"\n{dept}: {count}"
        
        report += f"""

CATEGORY BREAKDOWN
-----------------"""
        
        for category, count in category_stats.most_common():
            report += f"\n{category}: {count}"
        
        report += f"""

PERFORMANCE METRICS
-------------------
Average Resolution Time: {avg_resolution_time:.1f} hours
Resolution Rate: {(closed_tickets/total_tickets*100) if total_tickets > 0 else 0:.1f}%
SLA Compliance Rate: {((total_tickets-sla_breached_tickets)/total_tickets*100) if total_tickets > 0 else 0:.1f}%

RECENT ACTIVITY
--------------"""
        
        # Show last 5 tickets of the day
        recent_tickets = sorted(today_tickets, key=lambda x: x.created_date, reverse=True)[:5]
        for ticket in recent_tickets:
            report += f"\n{ticket.ticket_id} - {ticket.category} - {ticket.status} - {ticket.priority}"
        
        report += f"""

{'='*60}
End of Daily Report
{'='*60}
"""
        
        # Save report to file
        self._save_report(f"daily_report_{today_str}.txt", report)
        
        # Log report generation
        self.logger.log_event(f"Daily report generated for {today_str}")
        
        return report
    
    def generate_monthly_report(self) -> str:
        """Generate monthly trend report"""
        now = datetime.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        month_str = month_start.strftime("%Y-%m")
        
        # Get all tickets
        all_tickets = self.ticket_manager.get_all_tickets()
        
        # Filter tickets for current month
        month_tickets = [
            ticket for ticket in all_tickets 
            if datetime.strptime(ticket.created_date, "%Y-%m-%d %H:%M:%S") >= month_start
        ]
        
        # Calculate statistics
        total_tickets = len(month_tickets)
        open_tickets = len([t for t in month_tickets if t.status != "Closed"])
        closed_tickets = len([t for t in month_tickets if t.status == "Closed"])
        high_priority_tickets = len([t for t in month_tickets if t.priority in ["P1", "P2"]])
        sla_breached_tickets = len([t for t in month_tickets if t.is_sla_breached()])
        
        # Most common issues
        category_counter = Counter([t.category for t in month_tickets])
        most_common_issue = category_counter.most_common(1)[0] if category_counter else ("None", 0)
        
        # Department with most incidents
        department_counter = Counter([t.department for t in month_tickets])
        dept_with_most_incidents = department_counter.most_common(1)[0] if department_counter else ("None", 0)
        
        # Average resolution time
        closed_month = [t for t in month_tickets if t.status == "Closed" and t.resolution_date]
        resolution_times = []
        
        for ticket in closed_month:
            created_time = datetime.strptime(ticket.created_date, "%Y-%m-%d %H:%M:%S")
            resolution_time = datetime.strptime(ticket.resolution_date, "%Y-%m-%d %H:%M:%S")
            resolution_hours = (resolution_time - created_time).total_seconds() / 3600
            resolution_times.append(resolution_hours)
        
        avg_resolution_time = sum(resolution_times) / len(resolution_times) if resolution_times else 0
        
        # Weekly breakdown
        weekly_stats = defaultdict(lambda: {'total': 0, 'closed': 0})
        
        for ticket in month_tickets:
            created_date = datetime.strptime(ticket.created_date, "%Y-%m-%d %H:%M:%S")
            week_num = created_date.isocalendar()[1]
            weekly_stats[week_num]['total'] += 1
            if ticket.status == "Closed":
                weekly_stats[week_num]['closed'] += 1
        
        # Priority trends
        priority_trends = defaultdict(int)
        for ticket in month_tickets:
            priority_trends[ticket.priority] += 1
        
        # SLA performance
        sla_performance = {
            'P1': {'total': 0, 'breached': 0},
            'P2': {'total': 0, 'breached': 0},
            'P3': {'total': 0, 'breached': 0},
            'P4': {'total': 0, 'breached': 0}
        }
        
        for ticket in month_tickets:
            sla_performance[ticket.priority]['total'] += 1
            if ticket.is_sla_breached():
                sla_performance[ticket.priority]['breached'] += 1
        
        # Generate report
        report = f"""
{'='*60}
MONTHLY IT SERVICE DESK REPORT
Period: {month_str}
{'='*60}

EXECUTIVE SUMMARY
-----------------
Total Tickets: {total_tickets}
Open Tickets: {open_tickets}
Closed Tickets: {closed_tickets}
Overall Resolution Rate: {(closed_tickets/total_tickets*100) if total_tickets > 0 else 0:.1f}%

KEY INSIGHTS
------------
Most Common Issue: {most_common_issue[0]} ({most_common_issue[1]} occurrences)
Department with Most Incidents: {dept_with_most_incidents[0]} ({dept_with_most_incidents[1]} tickets)
Average Resolution Time: {avg_resolution_time:.1f} hours
High Priority Tickets: {high_priority_tickets}
SLA Breached Tickets: {sla_breached_tickets}

PRIORITY DISTRIBUTION
---------------------"""
        
        for priority in ['P1', 'P2', 'P3', 'P4']:
            count = priority_trends.get(priority, 0)
            percentage = (count / total_tickets * 100) if total_tickets > 0 else 0
            report += f"\n{priority}: {count} ({percentage:.1f}%)"
        
        report += f"""

SLA PERFORMANCE BY PRIORITY
----------------------------"""
        
        for priority in ['P1', 'P2', 'P3', 'P4']:
            total = sla_performance[priority]['total']
            breached = sla_performance[priority]['breached']
            compliance_rate = ((total - breached) / total * 100) if total > 0 else 0
            report += f"\n{priority}: {total} tickets, {breached} breached, {compliance_rate:.1f}% compliant"
        
        report += f"""

TOP 10 ISSUE CATEGORIES
-----------------------"""
        
        for category, count in category_counter.most_common(10):
            percentage = (count / total_tickets * 100) if total_tickets > 0 else 0
            report += f"\n{category}: {count} ({percentage:.1f}%)"
        
        report += f"""

DEPARTMENT BREAKDOWN
-------------------"""
        
        for dept, count in department_counter.most_common():
            percentage = (count / total_tickets * 100) if total_tickets > 0 else 0
            report += f"\n{dept}: {count} ({percentage:.1f}%)"
        
        report += f"""

WEEKLY TRENDS
-------------"""
        
        for week_num in sorted(weekly_stats.keys()):
            week_total = weekly_stats[week_num]['total']
            week_closed = weekly_stats[week_num]['closed']
            closure_rate = (week_closed / week_total * 100) if week_total > 0 else 0
            report += f"\nWeek {week_num}: {week_total} tickets, {week_closed} closed ({closure_rate:.1f}% rate)"
        
        report += f"""

PROBLEM RECORDS
---------------"""
        
        problem_records = self.ticket_manager.get_problem_records()
        month_problems = [
            problem for problem in problem_records 
            if datetime.strptime(problem.created_date, "%Y-%m-%d %H:%M:%S") >= month_start
        ]
        
        report += f"\nTotal Problem Records: {len(month_problems)}"
        
        for problem in month_problems[:5]:  # Show top 5
            report += f"\n- {problem.problem_id}: {problem.issue_type} ({problem.occurrence_count} occurrences)"
        
        report += f"""

RECOMMENDATIONS
---------------
1. Focus on resolving {most_common_issue[0]} issues - most frequent problem
2. Provide additional support to {dept_with_most_incidents[0]} department
3. {'Improve SLA compliance for P1 tickets' if sla_performance['P1']['breached'] > 0 else 'Maintain good SLA performance'}
4. {'Investigate root causes for repeated issues' if len(month_problems) > 0 else 'Continue proactive monitoring'}
5. {'Review resolution processes to reduce average time' if avg_resolution_time > 8 else 'Maintain efficient resolution times'}

{'='*60}
End of Monthly Report
{'='*60}
"""
        
        # Save report to file
        self._save_report(f"monthly_report_{month_str}.txt", report)
        
        # Log report generation
        self.logger.log_event(f"Monthly report generated for {month_str}")
        
        return report
    
    def generate_sla_report(self) -> str:
        """Generate SLA compliance report"""
        all_tickets = self.ticket_manager.get_all_tickets()
        open_tickets = [t for t in all_tickets if t.status != "Closed"]
        
        # SLA breached tickets
        sla_breached = [t for t in open_tickets if t.is_sla_breached()]
        
        # Tickets needing escalation
        escalation_needed = [t for t in open_tickets if t.needs_escalation()]
        
        report = f"""
{'='*60}
SLA COMPLIANCE REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*60}

OPEN TICKETS: {len(open_tickets)}
SLA BREACHED: {len(sla_breached)}
ESCALATION NEEDED: {len(escalation_needed)}

SLA BREACHED TICKETS
-------------------"""
        
        for ticket in sla_breached:
            deadline = datetime.strptime(ticket.sla_deadline, "%Y-%m-%d %H:%M:%S")
            overdue_hours = (datetime.now() - deadline).total_seconds() / 3600
            report += f"\n{ticket.ticket_id} - {ticket.category} - {ticket.priority} - Overdue by {overdue_hours:.1f} hours"
        
        report += f"""

ESCALATION NEEDED
-----------------"""
        
        for ticket in escalation_needed:
            report += f"\n{ticket.ticket_id} - {ticket.category} - {ticket.priority} - {ticket.status}"
        
        report += f"""

{'='*60}
End of SLA Report
{'='*60}
"""
        
        return report
    
    def generate_department_report(self, department: str) -> str:
        """Generate department-specific report"""
        dept_tickets = self.ticket_manager.get_tickets_by_department(department)
        
        if not dept_tickets:
            return f"No tickets found for department: {department}"
        
        # Calculate statistics
        total_tickets = len(dept_tickets)
        open_tickets = len([t for t in dept_tickets if t.status != "Closed"])
        closed_tickets = len([t for t in dept_tickets if t.status == "Closed"])
        
        # Category breakdown
        category_stats = Counter([t.category for t in dept_tickets])
        
        # Priority breakdown
        priority_stats = Counter([t.priority for t in dept_tickets])
        
        report = f"""
{'='*60}
DEPARTMENT REPORT: {department.upper()}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*60}

SUMMARY
-------
Total Tickets: {total_tickets}
Open Tickets: {open_tickets}
Closed Tickets: {closed_tickets}
Resolution Rate: {(closed_tickets/total_tickets*100):.1f}%

CATEGORIES
----------"""
        
        for category, count in category_stats.most_common():
            percentage = (count / total_tickets * 100) if total_tickets > 0 else 0
            report += f"\n{category}: {count} ({percentage:.1f}%)"
        
        report += f"""

PRIORITIES
----------"""
        
        for priority in ['P1', 'P2', 'P3', 'P4']:
            count = priority_stats.get(priority, 0)
            percentage = (count / total_tickets * 100) if total_tickets > 0 else 0
            report += f"\n{priority}: {count} ({percentage:.1f}%)"
        
        report += f"""

{'='*60}
End of Department Report
{'='*60}
"""
        
        return report
    
    def export_tickets_to_csv(self, filename: str = None) -> str:
        """Export all tickets to CSV"""
        if not filename:
            filename = f"tickets_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        try:
            all_tickets = self.ticket_manager.get_all_tickets()
            tickets_data = [ticket.to_dict() for ticket in all_tickets]
            
            self.file_manager.export_tickets_to_csv(tickets_data, filename)
            
            self.logger.log_event(f"Tickets exported to CSV: {filename}")
            return f"Tickets exported successfully to {filename}"
            
        except Exception as e:
            error_msg = f"Error exporting tickets: {e}"
            self.logger.log_error(error_msg)
            return error_msg
    
    def _save_report(self, filename: str, content: str):
        """Save report to file"""
        try:
            filepath = os.path.join("data", filename)
            with open(filepath, 'w', encoding='utf-8') as file:
                file.write(content)
        except Exception as e:
            self.logger.log_error(f"Error saving report {filename}: {e}")

class ReportScheduler:
    """Schedules automatic report generation"""
    
    def __init__(self, ticket_manager: TicketManager):
        self.ticket_manager = ticket_manager
        self.report_generator = ReportGenerator(ticket_manager)
        self.logger = Logger()
    
    def generate_scheduled_reports(self):
        """Generate scheduled reports based on current time"""
        now = datetime.now()
        
        # Daily report (run at 8 AM)
        if now.hour == 8 and now.minute < 5:  # Within first 5 minutes of 8 AM
            try:
                self.report_generator.generate_daily_report()
                self.logger.log_event("Scheduled daily report generated")
            except Exception as e:
                self.logger.log_error(f"Error generating scheduled daily report: {e}")
        
        # Monthly report (run on 1st of month at 9 AM)
        if now.day == 1 and now.hour == 9 and now.minute < 5:
            try:
                self.report_generator.generate_monthly_report()
                self.logger.log_event("Scheduled monthly report generated")
            except Exception as e:
                self.logger.log_error(f"Error generating scheduled monthly report: {e}")
        
        # SLA report (run every 4 hours)
        if now.hour % 4 == 0 and now.minute < 5:
            try:
                self.report_generator.generate_sla_report()
                self.logger.log_event("Scheduled SLA report generated")
            except Exception as e:
                self.logger.log_error(f"Error generating scheduled SLA report: {e}")
