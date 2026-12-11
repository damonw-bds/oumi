# Employee Scheduling System

A complete employee vacation time database system for managing employee data and scheduling vacation time.

## Features

- **Employee Management**: Add, update, delete, and retrieve employee records
- **Vacation Requests**: Submit, approve, reject, and track vacation requests
- **Balance Tracking**: Automatic tracking of used, pending, and available vacation days
- **Conflict Detection**: Prevent overlapping vacation requests for the same employee
- **Request Status**: Track vacation requests through pending, approved, rejected, and cancelled states

## File Structure

- `models.py` - Data models for Employee, VacationRequest, and VacationBalance
- `database.py` - Database operations and SQLite management
- `example.py` - Example usage demonstrating all features
- `README.md` - This file

## Installation

Requires Python 3.7+. No external dependencies needed (uses built-in `sqlite3`).

## Quick Start

```python
from database import EmployeeScheduleDB
from models import Employee, VacationRequest
from datetime import datetime
import uuid

# Initialize database
db = EmployeeScheduleDB("employee_schedule.db")

# Create an employee
emp = Employee(
    employee_id="EMP001",
    name="John Doe",
    email="john@company.com",
    department="Engineering",
    hire_date=datetime(2022, 1, 1),
    annual_vacation_days=20
)
db.add_employee(emp)

# Submit vacation request
req = VacationRequest(
    request_id=str(uuid.uuid4()),
    employee_id="EMP001",
    start_date=datetime(2026, 7, 1),
    end_date=datetime(2026, 7, 7),
    reason="Summer vacation"
)
db.submit_vacation_request(req)

# Approve request
db.approve_vacation_request(req.request_id, "MANAGER1")

# Check balance
balance = db.get_vacation_balance("EMP001")
print(f"Available days: {balance.available_days}")
```

## Running the Example

```bash
python example.py
```

This will:
1. Create a sample database
2. Add 3 employees
3. Submit 3 vacation requests
4. Approve 2 and reject 1
5. Display final vacation balances and request status report

## Database Schema

### Employees Table
- `employee_id` (PRIMARY KEY)
- `name`
- `email` (UNIQUE)
- `department`
- `hire_date`
- `annual_vacation_days`
- `created_at`

### Vacation Requests Table
- `request_id` (PRIMARY KEY)
- `employee_id` (FOREIGN KEY)
- `start_date`
- `end_date`
- `reason`
- `status` (pending, approved, rejected, cancelled)
- `approver_id`
- `approval_date`
- `created_at`

### Vacation Balance Table
- `employee_id` (PRIMARY KEY, FOREIGN KEY)
- `total_days`
- `used_days`
- `pending_days`

## API Reference

### Employee Operations

**`add_employee(employee: Employee) -> bool`**
- Add a new employee and initialize vacation balance

**`get_employee(employee_id: str) -> Optional[Employee]`**
- Retrieve employee by ID

**`get_all_employees() -> List[Employee]`**
- Get all employees

**`update_employee(employee: Employee) -> bool`**
- Update employee information

**`delete_employee(employee_id: str) -> bool`**
- Delete employee and related records

### Vacation Request Operations

**`submit_vacation_request(request: VacationRequest) -> bool`**
- Submit a vacation request (checks for conflicts and available balance)

**`get_vacation_request(request_id: str) -> Optional[VacationRequest]`**
- Retrieve request by ID

**`get_employee_vacation_requests(employee_id: str, status: Optional[VacationStatus] = None) -> List[VacationRequest]`**
- Get vacation requests for an employee, optionally filtered by status

**`approve_vacation_request(request_id: str, approver_id: str) -> bool`**
- Approve a pending vacation request

**`reject_vacation_request(request_id: str, approver_id: str) -> bool`**
- Reject a pending vacation request

### Balance Operations

**`get_vacation_balance(employee_id: str) -> Optional[VacationBalance]`**
- Get vacation balance for an employee

**`get_all_vacation_balances() -> List[VacationBalance]`**
- Get vacation balances for all employees

**`has_conflicts(employee_id: str, start_date: datetime, end_date: datetime) -> bool`**
- Check if dates conflict with approved vacation

## Data Models

### Employee
- `employee_id`: Unique identifier
- `name`: Employee name
- `email`: Email address (unique)
- `department`: Department name
- `hire_date`: Hiring date
- `annual_vacation_days`: Total vacation days per year (default: 20)
- `created_at`: Creation timestamp

### VacationRequest
- `request_id`: Unique identifier
- `employee_id`: Reference to employee
- `start_date`: Vacation start date
- `end_date`: Vacation end date
- `reason`: Reason for vacation
- `status`: VacationStatus enum (pending, approved, rejected, cancelled)
- `approver_id`: Manager who approved/rejected
- `approval_date`: Date of approval/rejection
- `created_at`: Creation timestamp
- `duration_days` (property): Calculated vacation duration

### VacationBalance
- `employee_id`: Reference to employee
- `total_days`: Total vacation days available
- `used_days`: Days already used
- `pending_days`: Days in pending requests
- `available_days` (property): Calculated available days

## Error Handling

The system includes error handling for:
- Duplicate employee IDs
- Non-existent employees
- Overlapping vacation requests
- Invalid state transitions
- Database integrity errors

All database operations use transactions with automatic rollback on errors.
