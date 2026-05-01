#!/usr/bin/env python3
"""
Ticket Management System
Handles ticket creation, updates, and ITIL-based problem management
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from .utils import Logger, FileManager

class Ticket:
    """Base ticket class with encapsulation"""
    
    def __init__(self, employee_name: str, department: str, issue_description: str, category: str):
        self._ticket_id = self._generate_ticket_id()
        self._employee_name = employee_name
        self._department = department
        self._issue_description = issue_description
        self._category = category
        self._priority = self._assign_priority(category)
        self._status = "Open"
        self._created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._resolution_date = None
        self._sla_deadline = self._calculate_sla_deadline()
        
    def _generate_ticket_id(self) -> str:
        """Generate unique ticket ID"""
        return f"TICKET-{uuid.uuid4().hex[:4].upper()}"
    
    def _assign_priority(self, category: str) -> str:
        """Assign priority based on issue type"""
        priority_map = {
            'server down': 'P1',
            'server': 'P1',
            'internet down': 'P2',
            'internet': 'P2',
            'laptop slow': 'P3',
            'laptop': 'P3',
            'password reset': 'P4',
            'password': 'P4',
            'printer': 'P3',
            'outlook': 'P3',
            'application': 'P3',
            'disk space': 'P2',
            'cpu': 'P2'
        }
        
        category_lower = category.lower()
        for key, priority in priority_map.items():
            if key in category_lower:
                return priority
        
        return 'P3'  # Default priority
    
    def _calculate_sla_deadline(self) -> str:
        """Calculate SLA deadline based on priority"""
        sla_hours = {
            'P1': 1,
            'P2': 4,
            'P3': 8,
            'P4': 24
        }
        
        deadline = datetime.now() + timedelta(hours=sla_hours.get(self._priority, 8))
        return deadline.strftime("%Y-%m-%d %H:%M:%S")
    
    # Property getters for encapsulation
    @property
    def ticket_id(self) -> str:
        return self._ticket_id
    
    @property
    def employee_name(self) -> str:
        return self._employee_name
    
    @property
    def department(self) -> str:
        return self._department
    
    @property
    def issue_description(self) -> str:
        return self._issue_description
    
    @property
    def category(self) -> str:
        return self._category
    
    @property
    def priority(self) -> str:
        return self._priority
    
    @property
    def status(self) -> str:
        return self._status
    
    @property
    def created_date(self) -> str:
        return self._created_date
    
    @property
    def resolution_date(self) -> Optional[str]:
        return self._resolution_date
    
    @property
    def sla_deadline(self) -> str:
        return self._sla_deadline
    
    # Setter methods with validation
    def update_status(self, new_status: str):
        """Update ticket status with validation"""
        valid_statuses = ["Open", "In Progress", "Closed"]
        if new_status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {valid_statuses}")
        
        self._status = new_status
        if new_status == "Closed":
            self._resolution_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def is_sla_breached(self) -> bool:
        """Check if SLA is breached"""
        if self._status == "Closed":
            return False
        
        current_time = datetime.now()
        deadline_time = datetime.strptime(self._sla_deadline, "%Y-%m-%d %H:%M:%S")
        
        return current_time > deadline_time
    
    def needs_escalation(self) -> bool:
        """Check if ticket needs escalation"""
        if self._status == "Closed":
            return False
        
        created_time = datetime.strptime(self._created_date, "%Y-%m-%d %H:%M:%S")
        current_time = datetime.now()
        elapsed_hours = (current_time - created_time).total_seconds() / 3600
        
        escalation_rules = {
            'P1': 0.5,  # 30 minutes
            'P2': 2,     # 2 hours
            'P3': 6,     # 6 hours
            'P4': 18     # 18 hours
        }
        
        return elapsed_hours > escalation_rules.get(self._priority, 6)
    
    def to_dict(self) -> Dict:
        """Convert ticket to dictionary for JSON serialization"""
        return {
            'ticket_id': self._ticket_id,
            'employee_name': self._employee_name,
            'department': self._department,
            'issue_description': self._issue_description,
            'category': self._category,
            'priority': self._priority,
            'status': self._status,
            'created_date': self._created_date,
            'resolution_date': self._resolution_date,
            'sla_deadline': self._sla_deadline,
            'ticket_type': 'Ticket'
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Create ticket from dictionary"""
        ticket = cls(
            data['employee_name'],
            data['department'],
            data['issue_description'],
            data['category']
        )
        ticket._ticket_id = data['ticket_id']
        ticket._priority = data['priority']
        ticket._status = data['status']
        ticket._created_date = data['created_date']
        ticket._resolution_date = data.get('resolution_date')
        ticket._sla_deadline = data['sla_deadline']
        return ticket

class IncidentTicket(Ticket):
    """Incident Management ticket - inherits from Ticket"""
    
    def __init__(self, employee_name: str, department: str, issue_description: str, category: str, 
                 impact: str = "Medium", urgency: str = "Medium"):
        super().__init__(employee_name, department, issue_description, category)
        self._impact = impact
        self._urgency = urgency
        self._incident_type = self._classify_incident()
        
    def _classify_incident(self) -> str:
        """Classify incident type based on category and description"""
        desc_lower = self._issue_description.lower()
        cat_lower = self._category.lower()
        
        if 'crash' in desc_lower or 'down' in cat_lower:
            return 'Service Disruption'
        elif 'slow' in desc_lower or 'performance' in desc_lower:
            return 'Performance Issue'
        elif 'access' in desc_lower or 'login' in desc_lower:
            return 'Access Issue'
        else:
            return 'General Incident'
    
    @property
    def impact(self) -> str:
        return self._impact
    
    @property
    def urgency(self) -> str:
        return self._urgency
    
    @property
    def incident_type(self) -> str:
        return self._incident_type
    
    def to_dict(self) -> Dict:
        """Convert incident ticket to dictionary"""
        data = super().to_dict()
        data.update({
            'impact': self._impact,
            'urgency': self._urgency,
            'incident_type': self._incident_type,
            'ticket_type': 'IncidentTicket'
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Create incident ticket from dictionary"""
        incident = cls(
            data['employee_name'],
            data['department'],
            data['issue_description'],
            data['category'],
            data.get('impact', 'Medium'),
            data.get('urgency', 'Medium')
        )
        incident._ticket_id = data['ticket_id']
        incident._priority = data['priority']
        incident._status = data['status']
        incident._created_date = data['created_date']
        incident._resolution_date = data.get('resolution_date')
        incident._sla_deadline = data['sla_deadline']
        return incident

class ServiceRequest(Ticket):
    """Service Request ticket - inherits from Ticket"""
    
    def __init__(self, employee_name: str, department: str, issue_description: str, category: str,
                 request_type: str = "Standard", approval_required: bool = False):
        super().__init__(employee_name, department, issue_description, category)
        self._request_type = request_type
        self._approval_required = approval_required
        self._approved = not approval_required  # Auto-approve if not required
        
    @property
    def request_type(self) -> str:
        return self._request_type
    
    @property
    def approval_required(self) -> bool:
        return self._approval_required
    
    @property
    def approved(self) -> bool:
        return self._approved
    
    def approve_request(self):
        """Approve the service request"""
        if self._approval_required:
            self._approved = True
    
    def to_dict(self) -> Dict:
        """Convert service request to dictionary"""
        data = super().to_dict()
        data.update({
            'request_type': self._request_type,
            'approval_required': self._approval_required,
            'approved': self._approved,
            'ticket_type': 'ServiceRequest'
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Create service request from dictionary"""
        service_req = cls(
            data['employee_name'],
            data['department'],
            data['issue_description'],
            data['category'],
            data.get('request_type', 'Standard'),
            data.get('approval_required', False)
        )
        service_req._ticket_id = data['ticket_id']
        service_req._priority = data['priority']
        service_req._status = data['status']
        service_req._created_date = data['created_date']
        service_req._resolution_date = data.get('resolution_date')
        service_req._sla_deadline = data['sla_deadline']
        service_req._approved = data.get('approved', True)
        return service_req

class ProblemRecord:
    """Problem Management record for ITIL"""
    
    def __init__(self, issue_type: str, related_tickets: List[str]):
        self._problem_id = self._generate_problem_id()
        self._issue_type = issue_type
        self._related_tickets = related_tickets
        self._occurrence_count = len(related_tickets)
        self._status = "Under Investigation"
        self._created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._root_cause = ""
        self._workaround = ""
        self._permanent_solution = ""
        
    def _generate_problem_id(self) -> str:
        """Generate unique problem ID"""
        return f"PROB-{uuid.uuid4().hex[:4].upper()}"
    
    @property
    def problem_id(self) -> str:
        return self._problem_id
    
    @property
    def issue_type(self) -> str:
        return self._issue_type
    
    @property
    def occurrence_count(self) -> int:
        return self._occurrence_count
    
    @property
    def status(self) -> str:
        return self._status
    
    @property
    def created_date(self) -> str:
        return self._created_date
    
    @property
    def root_cause(self) -> str:
        return self._root_cause
    
    @property
    def workaround(self) -> str:
        return self._workaround
    
    @property
    def permanent_solution(self) -> str:
        return self._permanent_solution
    
    def update_status(self, new_status: str):
        """Update problem status"""
        valid_statuses = ["Under Investigation", "Known Error", "Resolved", "Closed"]
        if new_status in valid_statuses:
            self._status = new_status
    
    def set_root_cause(self, cause: str):
        """Set root cause analysis"""
        self._root_cause = cause
    
    def set_workaround(self, workaround: str):
        """Set workaround solution"""
        self._workaround = workaround
    
    def set_permanent_solution(self, solution: str):
        """Set permanent solution"""
        self._permanent_solution = solution
    
    def to_dict(self) -> Dict:
        """Convert problem record to dictionary"""
        return {
            'problem_id': self._problem_id,
            'issue_type': self._issue_type,
            'related_tickets': self._related_tickets,
            'occurrence_count': self._occurrence_count,
            'status': self._status,
            'created_date': self._created_date,
            'root_cause': self._root_cause,
            'workaround': self._workaround,
            'permanent_solution': self._permanent_solution
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Create problem record from dictionary"""
        problem = cls(data['issue_type'], data['related_tickets'])
        problem._problem_id = data['problem_id']
        problem._status = data['status']
        problem._created_date = data['created_date']
        problem._root_cause = data.get('root_cause', '')
        problem._workaround = data.get('workaround', '')
        problem._permanent_solution = data.get('permanent_solution', '')
        return problem

class TicketManager:
    """Main ticket management class"""
    
    def __init__(self):
        self.logger = Logger()
        self.file_manager = FileManager()
        self.tickets: List[Ticket] = []
        self.problem_records: List[ProblemRecord] = []
        self._load_tickets()
        self._load_problem_records()
    
    def _load_tickets(self):
        """Load tickets from JSON file"""
        try:
            tickets_data = self.file_manager.load_tickets()
            for ticket_data in tickets_data:
                ticket_type = ticket_data.get('ticket_type', 'Ticket')
                
                if ticket_type == 'IncidentTicket':
                    ticket = IncidentTicket.from_dict(ticket_data)
                elif ticket_type == 'ServiceRequest':
                    ticket = ServiceRequest.from_dict(ticket_data)
                else:
                    ticket = Ticket.from_dict(ticket_data)
                
                self.tickets.append(ticket)
                
        except FileNotFoundError:
            self.logger.log_event("Tickets file not found, starting with empty list")
        except Exception as e:
            self.logger.log_event(f"Error loading tickets: {e}")
    
    def _load_problem_records(self):
        """Load problem records from JSON file"""
        try:
            problems_data = self.file_manager.load_problem_records()
            for problem_data in problems_data:
                problem = ProblemRecord.from_dict(problem_data)
                self.problem_records.append(problem)
                
        except FileNotFoundError:
            self.logger.log_event("Problem records file not found, starting with empty list")
        except Exception as e:
            self.logger.log_event(f"Error loading problem records: {e}")
    
    def _save_tickets(self):
        """Save tickets to JSON file"""
        try:
            tickets_data = [ticket.to_dict() for ticket in self.tickets]
            self.file_manager.save_tickets(tickets_data)
            self.file_manager.create_backup(tickets_data)
            
        except Exception as e:
            self.logger.log_event(f"Error saving tickets: {e}")
    
    def _save_problem_records(self):
        """Save problem records to JSON file"""
        try:
            problems_data = [problem.to_dict() for problem in self.problem_records]
            self.file_manager.save_problem_records(problems_data)
            
        except Exception as e:
            self.logger.log_event(f"Error saving problem records: {e}")
    
    def create_ticket(self, employee_name: str, department: str, issue_description: str, category: str) -> Ticket:
        """Create a new ticket"""
        # Determine ticket type based on category
        category_lower = category.lower()
        
        if 'password' in category_lower or 'access' in category_lower or 'request' in category_lower:
            ticket = ServiceRequest(employee_name, department, issue_description, category)
        elif 'crash' in issue_description.lower() or 'down' in category_lower or 'error' in issue_description.lower():
            ticket = IncidentTicket(employee_name, department, issue_description, category)
        else:
            ticket = Ticket(employee_name, department, issue_description, category)
        
        self.tickets.append(ticket)
        self._save_tickets()
        
        # Check for problem creation (5 occurrences of same issue)
        self._check_for_problem_creation(category)
        
        # Check SLA and escalation
        self._check_sla_and_escalation(ticket)
        
        return ticket
    
    def _check_for_problem_creation(self, issue_type: str):
        """Check if a problem record should be created (5 occurrences)"""
        # Count similar tickets
        similar_tickets = [
            t for t in self.tickets 
            if t.category.lower() == issue_type.lower() 
            and t.created_date
        ]
        
        if len(similar_tickets) >= 5:
            # Check if problem record already exists
            existing_problem = None
            for problem in self.problem_records:
                if problem.issue_type.lower() == issue_type.lower():
                    existing_problem = problem
                    break
            
            if not existing_problem:
                # Create new problem record
                related_ticket_ids = [t.ticket_id for t in similar_tickets[-5:]]
                problem = ProblemRecord(issue_type, related_ticket_ids)
                self.problem_records.append(problem)
                self._save_problem_records()
                
                self.logger.log_event(f"Problem record created: {problem.problem_id} for issue: {issue_type}")
    
    def _check_sla_and_escalation(self, ticket: Ticket):
        """Check SLA breach and escalation needs"""
        if ticket.is_sla_breached():
            self.logger.log_event(f"SLA BREACHED: Ticket {ticket.ticket_id}")
            print(f"ALERT: SLA Breached for Ticket {ticket.ticket_id}!")
        
        if ticket.needs_escalation():
            self.logger.log_event(f"ESCALATION NEEDED: Ticket {ticket.ticket_id}")
            print(f"ALERT: Escalation needed for Ticket {ticket.ticket_id}!")
    
    def get_all_tickets(self) -> List[Ticket]:
        """Get all tickets"""
        return self.tickets
    
    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        """Get ticket by ID with fuzzy matching"""
        if not ticket_id:
            return None
        
        # Clean the input - remove extra spaces and convert to uppercase
        clean_id = ticket_id.strip().upper()
        
        # First try exact match
        for ticket in self.tickets:
            if ticket.ticket_id.upper() == clean_id:
                return ticket
        
        # Then try partial match (if user enters only part of ID)
        if len(clean_id) >= 4:  # Only if partial ID is at least 4 characters
            for ticket in self.tickets:
                if clean_id in ticket.ticket_id.upper():
                    return ticket
        
        return None
    
    def update_ticket_status(self, ticket_id: str, new_status: str) -> bool:
        """Update ticket status"""
        ticket = self.get_ticket(ticket_id)
        if ticket:
            ticket.update_status(new_status)
            self._save_tickets()
            self._check_sla_and_escalation(ticket)
            return True
        return False
    
    def close_ticket(self, ticket_id: str) -> bool:
        """Close a ticket"""
        return self.update_ticket_status(ticket_id, "Closed")
    
    def delete_ticket(self, ticket_id: str) -> bool:
        """Delete a ticket"""
        ticket = self.get_ticket(ticket_id)
        if ticket:
            self.tickets.remove(ticket)
            self._save_tickets()
            return True
        return False
    
    def get_problem_records(self) -> List[ProblemRecord]:
        """Get all problem records"""
        return self.problem_records
    
    def get_tickets_by_priority(self, priority: str) -> List[Ticket]:
        """Get tickets by priority level"""
        return [t for t in self.tickets if t.priority == priority]
    
    def get_open_tickets(self) -> List[Ticket]:
        """Get all open tickets"""
        return [t for t in self.tickets if t.status != "Closed"]
    
    def get_sla_breached_tickets(self) -> List[Ticket]:
        """Get all SLA breached tickets"""
        return [t for t in self.tickets if t.is_sla_breached()]
    
    def get_tickets_by_department(self, department: str) -> List[Ticket]:
        """Get tickets by department"""
        return [t for t in self.tickets if t.department.lower() == department.lower()]
    
    def get_statistics(self) -> Dict:
        """Get ticket statistics"""
        total_tickets = len(self.tickets)
        open_tickets = len(self.get_open_tickets())
        closed_tickets = total_tickets - open_tickets
        sla_breached = len(self.get_sla_breached_tickets())
        
        priority_stats = {}
        for priority in ['P1', 'P2', 'P3', 'P4']:
            priority_stats[priority] = len(self.get_tickets_by_priority(priority))
        
        return {
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'closed_tickets': closed_tickets,
            'sla_breached': sla_breached,
            'priority_stats': priority_stats,
            'problem_records': len(self.problem_records)
        }
