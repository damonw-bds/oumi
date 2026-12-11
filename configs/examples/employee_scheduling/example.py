"""Example usage of employee scheduling system."""
import uuid
from datetime import datetime, timedelta
from database import EmployeeScheduleDB
from models import Employee, VacationRequest, VacationStatus


def example_usage():
    """Demonstrate employee scheduling database."""
    
    # Initialize database
    db = EmployeeScheduleDB("employee_schedule.db")
    print("✓ Database initialized\n")
    
    # Create employees
    print("=" * 50)
    print("CREATING EMPLOYEES")
    print("=" * 50)
    
    employees = [
        Employee(
            employee_id="EMP001",
            name="Alice Johnson",
            email="alice@company.com",
            department="Engineering",
            hire_date=datetime(2022, 1, 15),
            annual_vacation_days=20
        ),
        Employee(
            employee_id="EMP002",
            name="Bob Smith",
            email="bob@company.com",
            department="Marketing",
            hire_date=datetime(2021, 6, 1),
            annual_vacation_days=20
        ),
        Employee(
            employee_id="EMP003",
            name="Carol White",
            email="carol@company.com",
            department="Engineering",
            hire_date=datetime(2023, 3, 20),
            annual_vacation_days=15
        ),
    ]
    
    for emp in employees:
        if db.add_employee(emp):
            print(f"✓ Added: {emp.name} ({emp.employee_id})")
    
    print()
    
    # Display all employees
    print("=" * 50)
    print("ALL EMPLOYEES")
    print("=" * 50)
    for emp in db.get_all_employees():
        balance = db.get_vacation_balance(emp.employee_id)
        print(f"{emp.name:20} | {emp.department:12} | Available: {balance.available_days} days")
    
    print()
    
    # Submit vacation requests
    print("=" * 50)
    print("SUBMITTING VACATION REQUESTS")
    print("=" * 50)
    
    requests = [
        VacationRequest(
            request_id=str(uuid.uuid4()),
            employee_id="EMP001",
            start_date=datetime(2026, 7, 1),
            end_date=datetime(2026, 7, 7),
            reason="Summer vacation"
        ),
        VacationRequest(
            request_id=str(uuid.uuid4()),
            employee_id="EMP002",
            start_date=datetime(2026, 8, 15),
            end_date=datetime(2026, 8, 20),
            reason="Family visit"
        ),
        VacationRequest(
            request_id=str(uuid.uuid4()),
            employee_id="EMP003",
            start_date=datetime(2026, 9, 10),
            end_date=datetime(2026, 9, 12),
            reason="Personal days"
        ),
    ]
    
    for req in requests:
        if db.submit_vacation_request(req):
            print(f"✓ Request submitted: {req.employee_id} - {req.duration_days} days ({req.reason})")
        else:
            print(f"✗ Failed to submit request for {req.employee_id}")
    
    print()
    
    # Display pending requests
    print("=" * 50)
    print("PENDING VACATION REQUESTS")
    print("=" * 50)
    for emp in db.get_all_employees():
        pending = db.get_employee_vacation_requests(emp.employee_id, VacationStatus.PENDING)
        if pending:
            for req in pending:
                print(f"{emp.name:20} | {req.start_date.date()} to {req.end_date.date()} | {req.reason}")
    
    print()
    
    # Approve/reject requests
    print("=" * 50)
    print("PROCESSING REQUESTS")
    print("=" * 50)
    
    # Approve first two requests
    if requests:
        db.approve_vacation_request(requests[0].request_id, "MGR001")
        print(f"✓ Approved: {requests[0].employee_id} vacation")
        
        db.approve_vacation_request(requests[1].request_id, "MGR001")
        print(f"✓ Approved: {requests[1].employee_id} vacation")
        
        # Reject third request
        db.reject_vacation_request(requests[2].request_id, "MGR001")
        print(f"✓ Rejected: {requests[2].employee_id} vacation")
    
    print()
    
    # Display final balances
    print("=" * 50)
    print("VACATION BALANCE SUMMARY")
    print("=" * 50)
    for balance in db.get_all_vacation_balances():
        emp = db.get_employee(balance.employee_id)
        print(f"{emp.name:20} | Total: {balance.total_days} | Used: {balance.used_days} | Pending: {balance.pending_days} | Available: {balance.available_days}")
    
    print()
    
    # Display all requests by status
    print("=" * 50)
    print("REQUEST STATUS REPORT")
    print("=" * 50)
    for emp in db.get_all_employees():
        print(f"\n{emp.name}:")
        for status in VacationStatus:
            reqs = db.get_employee_vacation_requests(emp.employee_id, status)
            if reqs:
                for req in reqs:
                    print(f"  [{status.value.upper()}] {req.start_date.date()} to {req.end_date.date()} - {req.reason}")
            else:
                print(f"  [{status.value.upper()}] None")
    
    print()
    print("=" * 50)
    print("EXAMPLE COMPLETE")
    print("=" * 50)


if __name__ == "__main__":
    example_usage()
