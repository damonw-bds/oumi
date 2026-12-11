"""Database operations for employee scheduling."""
import sqlite3
from datetime import datetime
from typing import List, Optional
from contextlib import contextmanager
from models import Employee, VacationRequest, VacationBalance, VacationStatus


class EmployeeScheduleDB:
    """Database manager for employee scheduling."""
    
    def __init__(self, db_path: str = "employee_schedule.db"):
        """Initialize database connection."""
        self.db_path = db_path
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def init_database(self):
        """Create database tables."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Employees table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    employee_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    department TEXT NOT NULL,
                    hire_date TEXT NOT NULL,
                    annual_vacation_days INTEGER DEFAULT 20,
                    created_at TEXT NOT NULL
                )
            """)
            
            # Vacation requests table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS vacation_requests (
                    request_id TEXT PRIMARY KEY,
                    employee_id TEXT NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    approver_id TEXT,
                    approval_date TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
                )
            """)
            
            # Vacation balance table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS vacation_balance (
                    employee_id TEXT PRIMARY KEY,
                    total_days INTEGER NOT NULL,
                    used_days INTEGER DEFAULT 0,
                    pending_days INTEGER DEFAULT 0,
                    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
                )
            """)
    
    # Employee operations
    def add_employee(self, employee: Employee) -> bool:
        """Add a new employee."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO employees 
                    (employee_id, name, email, department, hire_date, annual_vacation_days, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    employee.employee_id,
                    employee.name,
                    employee.email,
                    employee.department,
                    employee.hire_date.isoformat(),
                    employee.annual_vacation_days,
                    employee.created_at.isoformat()
                ))
                
                # Initialize vacation balance
                cursor.execute("""
                    INSERT INTO vacation_balance (employee_id, total_days)
                    VALUES (?, ?)
                """, (employee.employee_id, employee.annual_vacation_days))
                
                return True
        except sqlite3.IntegrityError:
            print(f"Employee {employee.employee_id} already exists.")
            return False
    
    def get_employee(self, employee_id: str) -> Optional[Employee]:
        """Get employee by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
            row = cursor.fetchone()
            
            if row:
                return Employee(
                    employee_id=row['employee_id'],
                    name=row['name'],
                    email=row['email'],
                    department=row['department'],
                    hire_date=datetime.fromisoformat(row['hire_date']),
                    annual_vacation_days=row['annual_vacation_days'],
                    created_at=datetime.fromisoformat(row['created_at'])
                )
        return None
    
    def get_all_employees(self) -> List[Employee]:
        """Get all employees."""
        employees = []
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees")
            
            for row in cursor.fetchall():
                employees.append(Employee(
                    employee_id=row['employee_id'],
                    name=row['name'],
                    email=row['email'],
                    department=row['department'],
                    hire_date=datetime.fromisoformat(row['hire_date']),
                    annual_vacation_days=row['annual_vacation_days'],
                    created_at=datetime.fromisoformat(row['created_at'])
                ))
        return employees
    
    def update_employee(self, employee: Employee) -> bool:
        """Update employee information."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE employees 
                SET name = ?, email = ?, department = ?, hire_date = ?, annual_vacation_days = ?
                WHERE employee_id = ?
            """, (
                employee.name,
                employee.email,
                employee.department,
                employee.hire_date.isoformat(),
                employee.annual_vacation_days,
                employee.employee_id
            ))
            return cursor.rowcount > 0
    
    def delete_employee(self, employee_id: str) -> bool:
        """Delete employee and related records."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vacation_balance WHERE employee_id = ?", (employee_id,))
            cursor.execute("DELETE FROM vacation_requests WHERE employee_id = ?", (employee_id,))
            cursor.execute("DELETE FROM employees WHERE employee_id = ?", (employee_id,))
            return cursor.rowcount > 0
    
    # Vacation request operations
    def submit_vacation_request(self, request: VacationRequest) -> bool:
        """Submit a vacation request."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Check employee exists
                cursor.execute("SELECT employee_id FROM employees WHERE employee_id = ?", (request.employee_id,))
                if not cursor.fetchone():
                    print(f"Employee {request.employee_id} not found.")
                    return False
                
                # Check for overlapping requests
                cursor.execute("""
                    SELECT COUNT(*) as count FROM vacation_requests 
                    WHERE employee_id = ? 
                    AND status IN ('pending', 'approved')
                    AND (
                        (start_date <= ? AND end_date >= ?)
                        OR (start_date <= ? AND end_date >= ?)
                    )
                """, (request.employee_id, request.start_date.date(), request.start_date.date(),
                      request.end_date.date(), request.end_date.date()))
                
                if cursor.fetchone()['count'] > 0:
                    print("Overlapping vacation request already exists.")
                    return False
                
                # Insert request
                cursor.execute("""
                    INSERT INTO vacation_requests 
                    (request_id, employee_id, start_date, end_date, reason, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    request.request_id,
                    request.employee_id,
                    request.start_date.isoformat(),
                    request.end_date.isoformat(),
                    request.reason,
                    request.status.value,
                    request.created_at.isoformat()
                ))
                
                # Update pending days
                duration = request.duration_days
                cursor.execute("""
                    UPDATE vacation_balance 
                    SET pending_days = pending_days + ?
                    WHERE employee_id = ?
                """, (duration, request.employee_id))
                
                return True
        except sqlite3.IntegrityError as e:
            print(f"Error submitting vacation request: {e}")
            return False
    
    def get_vacation_request(self, request_id: str) -> Optional[VacationRequest]:
        """Get vacation request by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM vacation_requests WHERE request_id = ?", (request_id,))
            row = cursor.fetchone()
            
            if row:
                return VacationRequest(
                    request_id=row['request_id'],
                    employee_id=row['employee_id'],
                    start_date=datetime.fromisoformat(row['start_date']),
                    end_date=datetime.fromisoformat(row['end_date']),
                    reason=row['reason'],
                    status=VacationStatus(row['status']),
                    approver_id=row['approver_id'],
                    approval_date=datetime.fromisoformat(row['approval_date']) if row['approval_date'] else None,
                    created_at=datetime.fromisoformat(row['created_at'])
                )
        return None
    
    def get_employee_vacation_requests(self, employee_id: str, status: Optional[VacationStatus] = None) -> List[VacationRequest]:
        """Get vacation requests for an employee."""
        requests = []
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            if status:
                cursor.execute("""
                    SELECT * FROM vacation_requests 
                    WHERE employee_id = ? AND status = ?
                    ORDER BY start_date
                """, (employee_id, status.value))
            else:
                cursor.execute("""
                    SELECT * FROM vacation_requests 
                    WHERE employee_id = ?
                    ORDER BY start_date
                """, (employee_id,))
            
            for row in cursor.fetchall():
                requests.append(VacationRequest(
                    request_id=row['request_id'],
                    employee_id=row['employee_id'],
                    start_date=datetime.fromisoformat(row['start_date']),
                    end_date=datetime.fromisoformat(row['end_date']),
                    reason=row['reason'],
                    status=VacationStatus(row['status']),
                    approver_id=row['approver_id'],
                    approval_date=datetime.fromisoformat(row['approval_date']) if row['approval_date'] else None,
                    created_at=datetime.fromisoformat(row['created_at'])
                ))
        return requests
    
    def approve_vacation_request(self, request_id: str, approver_id: str) -> bool:
        """Approve a vacation request."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get request details
            cursor.execute("SELECT * FROM vacation_requests WHERE request_id = ?", (request_id,))
            row = cursor.fetchone()
            
            if not row:
                print(f"Request {request_id} not found.")
                return False
            
            if row['status'] != VacationStatus.PENDING.value:
                print(f"Request already {row['status']}")
                return False
            
            duration = (datetime.fromisoformat(row['end_date']).date() - 
                       datetime.fromisoformat(row['start_date']).date()).days + 1
            
            # Update request
            cursor.execute("""
                UPDATE vacation_requests 
                SET status = ?, approver_id = ?, approval_date = ?
                WHERE request_id = ?
            """, (VacationStatus.APPROVED.value, approver_id, datetime.now().isoformat(), request_id))
            
            # Update balance
            cursor.execute("""
                UPDATE vacation_balance 
                SET pending_days = pending_days - ?, used_days = used_days + ?
                WHERE employee_id = ?
            """, (duration, duration, row['employee_id']))
            
            return True
    
    def reject_vacation_request(self, request_id: str, approver_id: str) -> bool:
        """Reject a vacation request."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM vacation_requests WHERE request_id = ?", (request_id,))
            row = cursor.fetchone()
            
            if not row:
                return False
            
            duration = (datetime.fromisoformat(row['end_date']).date() - 
                       datetime.fromisoformat(row['start_date']).date()).days + 1
            
            cursor.execute("""
                UPDATE vacation_requests 
                SET status = ?, approver_id = ?, approval_date = ?
                WHERE request_id = ?
            """, (VacationStatus.REJECTED.value, approver_id, datetime.now().isoformat(), request_id))
            
            # Update balance - remove pending days
            cursor.execute("""
                UPDATE vacation_balance 
                SET pending_days = pending_days - ?
                WHERE employee_id = ?
            """, (duration, row['employee_id']))
            
            return True
    
    # Vacation balance operations
    def get_vacation_balance(self, employee_id: str) -> Optional[VacationBalance]:
        """Get vacation balance for an employee."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM vacation_balance WHERE employee_id = ?", (employee_id,))
            row = cursor.fetchone()
            
            if row:
                return VacationBalance(
                    employee_id=row['employee_id'],
                    total_days=row['total_days'],
                    used_days=row['used_days'],
                    pending_days=row['pending_days']
                )
        return None
    
    def get_all_vacation_balances(self) -> List[VacationBalance]:
        """Get vacation balances for all employees."""
        balances = []
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM vacation_balance")
            
            for row in cursor.fetchall():
                balances.append(VacationBalance(
                    employee_id=row['employee_id'],
                    total_days=row['total_days'],
                    used_days=row['used_days'],
                    pending_days=row['pending_days']
                ))
        return balances
    
    def has_conflicts(self, employee_id: str, start_date: datetime, end_date: datetime) -> bool:
        """Check if vacation request conflicts with approved time off."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) as count FROM vacation_requests 
                WHERE employee_id = ? 
                AND status = 'approved'
                AND (
                    (start_date <= ? AND end_date >= ?)
                    OR (start_date <= ? AND end_date >= ?)
                )
            """, (employee_id, end_date.date(), start_date.date(),
                  end_date.date(), start_date.date()))
            
            return cursor.fetchone()['count'] > 0
