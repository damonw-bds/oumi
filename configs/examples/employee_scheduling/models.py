"""Employee and vacation data models."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum


class VacationStatus(Enum):
    """Status of vacation requests."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


@dataclass
class Employee:
    """Employee record."""
    employee_id: str
    name: str
    email: str
    department: str
    hire_date: datetime
    annual_vacation_days: int = 20
    created_at: datetime = field(default_factory=datetime.now)
    
    def __repr__(self) -> str:
        return f"Employee(id={self.employee_id}, name={self.name}, department={self.department})"


@dataclass
class VacationRequest:
    """Vacation time request record."""
    request_id: str
    employee_id: str
    start_date: datetime
    end_date: datetime
    reason: str
    status: VacationStatus = VacationStatus.PENDING
    approver_id: Optional[str] = None
    approval_date: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    
    @property
    def duration_days(self) -> int:
        """Calculate vacation duration in days."""
        return (self.end_date - self.start_date).days + 1
    
    def __repr__(self) -> str:
        return f"VacationRequest(id={self.request_id}, employee_id={self.employee_id}, status={self.status.value})"


@dataclass
class VacationBalance:
    """Employee vacation balance tracking."""
    employee_id: str
    total_days: int
    used_days: int = 0
    pending_days: int = 0
    
    @property
    def available_days(self) -> int:
        """Calculate available vacation days."""
        return self.total_days - self.used_days - self.pending_days
    
    def __repr__(self) -> str:
        return f"VacationBalance(employee={self.employee_id}, available={self.available_days}/{self.total_days})"
