#!/usr/bin/env python3
"""
ITIL Module - Change Management and ITIL workflows
Implements Change Management, Incident Management, Service Request Management, and Problem Management
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from enum import Enum
from .utils import Logger, FileManager

class ChangeStatus(Enum):
    """Change request status enumeration"""
    PENDING = "Pending"
    ASSESSMENT = "Assessment"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    IMPLEMENTED = "Implemented"
    REVIEWED = "Reviewed"
    CLOSED = "Closed"

class ChangePriority(Enum):
    """Change request priority enumeration"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"

class ChangeCategory(Enum):
    """Change request category enumeration"""
    STANDARD = "Standard"
    NORMAL = "Normal"
    EMERGENCY = "Emergency"
    MAJOR = "Major"

class ChangeRequest:
    """Change Management class for ITIL Change Management"""
    
    def __init__(self, title: str, description: str, requester: str, 
                 category: ChangeCategory = ChangeCategory.NORMAL,
                 priority: ChangePriority = ChangePriority.MEDIUM):
        self._change_id = self._generate_change_id()
        self._title = title
        self._description = description
        self._requester = requester
        self._category = category
        self._priority = priority
        self._status = ChangeStatus.PENDING
        self._created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._assessment_date = None
        self._approval_date = None
        self._implementation_date = None
        self._review_date = None
        self._close_date = None
        self._risk_assessment = ""
        self._implementation_plan = ""
        self._rollback_plan = ""
        self._test_results = ""
        self._approver = ""
        self._implementer = ""
        self._reviewer = ""
        
    def _generate_change_id(self) -> str:
        """Generate unique change ID"""
        return f"CHG-{uuid.uuid4().hex[:4].upper()}"
    
    # Property getters for encapsulation
    @property
    def change_id(self) -> str:
        return self._change_id
    
    @property
    def title(self) -> str:
        return self._title
    
    @property
    def description(self) -> str:
        return self._description
    
    @property
    def requester(self) -> str:
        return self._requester
    
    @property
    def category(self) -> ChangeCategory:
        return self._category
    
    @property
    def priority(self) -> ChangePriority:
        return self._priority
    
    @property
    def status(self) -> ChangeStatus:
        return self._status
    
    @property
    def created_date(self) -> str:
        return self._created_date
    
    @property
    def risk_assessment(self) -> str:
        return self._risk_assessment
    
    @property
    def implementation_plan(self) -> str:
        return self._implementation_plan
    
    @property
    def rollback_plan(self) -> str:
        return self._rollback_plan
    
    @property
    def approver(self) -> str:
        return self._approver
    
    # Status update methods
    def move_to_assessment(self, assessor: str, risk_assessment: str):
        """Move change to assessment phase"""
        self._status = ChangeStatus.ASSESSMENT
        self._assessment_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._risk_assessment = risk_assessment
        self._approver = assessor
    
    def approve_change(self, approver: str, implementation_plan: str, rollback_plan: str):
        """Approve the change request"""
        self._status = ChangeStatus.APPROVED
        self._approval_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._approver = approver
        self._implementation_plan = implementation_plan
        self._rollback_plan = rollback_plan
    
    def reject_change(self, approver: str, reason: str):
        """Reject the change request"""
        self._status = ChangeStatus.REJECTED
        self._approval_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._approver = approver
        self._risk_assessment = reason
    
    def implement_change(self, implementer: str, test_results: str):
        """Implement the change"""
        self._status = ChangeStatus.IMPLEMENTED
        self._implementation_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._implementer = implementer
        self._test_results = test_results
    
    def review_change(self, reviewer: str, review_result: str):
        """Review the implemented change"""
        self._status = ChangeStatus.REVIEWED
        self._review_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._reviewer = reviewer
        self._test_results = review_result
    
    def close_change(self):
        """Close the change request"""
        self._status = ChangeStatus.CLOSED
        self._close_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def get_duration_days(self) -> int:
        """Calculate change duration in days"""
        if self._close_date:
            start = datetime.strptime(self._created_date, "%Y-%m-%d %H:%M:%S")
            end = datetime.strptime(self._close_date, "%Y-%m-%d %H:%M:%S")
            return (end - start).days
        return 0
    
    def to_dict(self) -> Dict:
        """Convert change request to dictionary"""
        return {
            'change_id': self._change_id,
            'title': self._title,
            'description': self._description,
            'requester': self._requester,
            'category': self._category.value,
            'priority': self._priority.value,
            'status': self._status.value,
            'created_date': self._created_date,
            'assessment_date': self._assessment_date,
            'approval_date': self._approval_date,
            'implementation_date': self._implementation_date,
            'review_date': self._review_date,
            'close_date': self._close_date,
            'risk_assessment': self._risk_assessment,
            'implementation_plan': self._implementation_plan,
            'rollback_plan': self._rollback_plan,
            'test_results': self._test_results,
            'approver': self._approver,
            'implementer': self._implementer,
            'reviewer': self._reviewer
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Create change request from dictionary"""
        change = cls(
            data['title'],
            data['description'],
            data['requester'],
            ChangeCategory(data['category']),
            ChangePriority(data['priority'])
        )
        change._change_id = data['change_id']
        change._status = ChangeStatus(data['status'])
        change._created_date = data['created_date']
        change._assessment_date = data.get('assessment_date')
        change._approval_date = data.get('approval_date')
        change._implementation_date = data.get('implementation_date')
        change._review_date = data.get('review_date')
        change._close_date = data.get('close_date')
        change._risk_assessment = data.get('risk_assessment', '')
        change._implementation_plan = data.get('implementation_plan', '')
        change._rollback_plan = data.get('rollback_plan', '')
        change._test_results = data.get('test_results', '')
        change._approver = data.get('approver', '')
        change._implementer = data.get('implementer', '')
        change._reviewer = data.get('reviewer', '')
        return change

class ChangeManager:
    """Manages change requests and ITIL change workflows"""
    
    def __init__(self):
        self.logger = Logger()
        self.file_manager = FileManager()
        self.changes: List[ChangeRequest] = []
        self._load_changes()
    
    def _load_changes(self):
        """Load change requests from JSON file"""
        try:
            changes_data = self.file_manager.load_change_requests()
            for change_data in changes_data:
                change = ChangeRequest.from_dict(change_data)
                self.changes.append(change)
        except FileNotFoundError:
            self.logger.log_event("Change requests file not found, starting with empty list")
        except Exception as e:
            self.logger.log_event(f"Error loading change requests: {e}")
    
    def _save_changes(self):
        """Save change requests to JSON file"""
        try:
            changes_data = [change.to_dict() for change in self.changes]
            self.file_manager.save_change_requests(changes_data)
        except Exception as e:
            self.logger.log_event(f"Error saving change requests: {e}")
    
    def create_change_request(self, title: str, description: str, requester: str,
                            category: str = "Normal", priority: str = "Medium") -> ChangeRequest:
        """Create a new change request"""
        try:
            change_category = ChangeCategory(category)
            change_priority = ChangePriority(priority)
            
            change = ChangeRequest(title, description, requester, change_category, change_priority)
            self.changes.append(change)
            self._save_changes()
            
            self.logger.log_event(f"Change request created: {change.change_id}")
            return change
            
        except ValueError as e:
            self.logger.log_error(f"Invalid change parameters: {e}")
            raise
    
    def get_change(self, change_id: str) -> Optional[ChangeRequest]:
        """Get change request by ID"""
        for change in self.changes:
            if change.change_id == change_id:
                return change
        return None
    
    def get_all_changes(self) -> List[ChangeRequest]:
        """Get all change requests"""
        return self.changes
    
    def get_changes_by_status(self, status: str) -> List[ChangeRequest]:
        """Get change requests by status"""
        try:
            change_status = ChangeStatus(status)
            return [change for change in self.changes if change.status == change_status]
        except ValueError:
            return []
    
    def get_changes_by_priority(self, priority: str) -> List[ChangeRequest]:
        """Get change requests by priority"""
        try:
            change_priority = ChangePriority(priority)
            return [change for change in self.changes if change.priority == change_priority]
        except ValueError:
            return []
    
    def get_pending_changes(self) -> List[ChangeRequest]:
        """Get all pending change requests"""
        return self.get_changes_by_status("Pending")
    
    def get_emergency_changes(self) -> List[ChangeRequest]:
        """Get all emergency change requests"""
        return [change for change in self.changes if change.category == ChangeCategory.EMERGENCY]
    
    def update_change_status(self, change_id: str, new_status: str, **kwargs) -> bool:
        """Update change request status"""
        change = self.get_change(change_id)
        if not change:
            return False
        
        try:
            if new_status == "Assessment":
                change.move_to_assessment(
                    kwargs.get('assessor', ''),
                    kwargs.get('risk_assessment', '')
                )
            elif new_status == "Approved":
                change.approve_change(
                    kwargs.get('approver', ''),
                    kwargs.get('implementation_plan', ''),
                    kwargs.get('rollback_plan', '')
                )
            elif new_status == "Rejected":
                change.reject_change(
                    kwargs.get('approver', ''),
                    kwargs.get('reason', '')
                )
            elif new_status == "Implemented":
                change.implement_change(
                    kwargs.get('implementer', ''),
                    kwargs.get('test_results', '')
                )
            elif new_status == "Reviewed":
                change.review_change(
                    kwargs.get('reviewer', ''),
                    kwargs.get('review_result', '')
                )
            elif new_status == "Closed":
                change.close_change()
            
            self._save_changes()
            self.logger.log_event(f"Change {change_id} status updated to {new_status}")
            return True
            
        except Exception as e:
            self.logger.log_error(f"Error updating change status: {e}")
            return False
    
    def get_change_statistics(self) -> Dict:
        """Get change request statistics"""
        total_changes = len(self.changes)
        
        status_stats = {}
        for status in ChangeStatus:
            status_count = len([c for c in self.changes if c.status == status])
            status_stats[status.value] = status_count
        
        priority_stats = {}
        for priority in ChangePriority:
            priority_count = len([c for c in self.changes if c.priority == priority])
            priority_stats[priority.value] = priority_count
        
        category_stats = {}
        for category in ChangeCategory:
            category_count = len([c for c in self.changes if c.category == category])
            category_stats[category.value] = category_count
        
        # Calculate average duration
        closed_changes = [c for c in self.changes if c.status == ChangeStatus.CLOSED]
        avg_duration = 0
        if closed_changes:
            total_duration = sum(c.get_duration_days() for c in closed_changes)
            avg_duration = total_duration / len(closed_changes)
        
        return {
            'total_changes': total_changes,
            'status_stats': status_stats,
            'priority_stats': priority_stats,
            'category_stats': category_stats,
            'average_duration_days': avg_duration,
            'closed_changes': len(closed_changes),
            'pending_changes': len(self.get_pending_changes()),
            'emergency_changes': len(self.get_emergency_changes())
        }
    
    def delete_change(self, change_id: str) -> bool:
        """Delete a change request"""
        change = self.get_change(change_id)
        if change:
            self.changes.remove(change)
            self._save_changes()
            self.logger.log_event(f"Change request deleted: {change_id}")
            return True
        return False

# ITIL Workflow Manager
class ITILWorkflowManager:
    """Manages ITIL workflows across different modules"""
    
    def __init__(self, change_manager: ChangeManager):
        self.change_manager = change_manager
        self.logger = Logger()
    
    def create_emergency_change(self, title: str, description: str, requester: str) -> ChangeRequest:
        """Create emergency change request with fast-track approval"""
        change = self.change_manager.create_change_request(
            title, description, requester, "Emergency", "Critical"
        )
        
        # Auto-approve emergency changes
        self.change_manager.update_change_status(
            change.change_id, "Approved",
            approver="Emergency Auto-Approval",
            implementation_plan="Emergency implementation plan",
            rollback_plan="Emergency rollback plan"
        )
        
        self.logger.log_event(f"Emergency change created and auto-approved: {change.change_id}")
        return change
    
    def get_overdue_changes(self) -> List[ChangeRequest]:
        """Get changes that are overdue for implementation"""
        overdue_changes = []
        
        for change in self.change_manager.get_all_changes():
            if change.status == ChangeStatus.APPROVED:
                approval_date = datetime.strptime(change.approval_date, "%Y-%m-%d %H:%M:%S")
                days_since_approval = (datetime.now() - approval_date).days
                
                # Emergency changes should be implemented within 1 day
                # Normal changes within 7 days
                # Major changes within 14 days
                if change.category == ChangeCategory.EMERGENCY and days_since_approval > 1:
                    overdue_changes.append(change)
                elif change.category == ChangeCategory.NORMAL and days_since_approval > 7:
                    overdue_changes.append(change)
                elif change.category == ChangeCategory.MAJOR and days_since_approval > 14:
                    overdue_changes.append(change)
        
        return overdue_changes
    
    def generate_change_calendar(self) -> List[Dict]:
        """Generate change calendar for upcoming implementations"""
        upcoming_changes = []
        
        for change in self.change_manager.get_all_changes():
            if change.status == ChangeStatus.APPROVED and change.approval_date:
                upcoming_changes.append({
                    'change_id': change.change_id,
                    'title': change.title,
                    'priority': change.priority.value,
                    'category': change.category.value,
                    'approval_date': change.approval_date,
                    'days_pending': (datetime.now() - datetime.strptime(change.approval_date, "%Y-%m-%d %H:%M:%S")).days
                })
        
        return sorted(upcoming_changes, key=lambda x: x['days_pending'])
