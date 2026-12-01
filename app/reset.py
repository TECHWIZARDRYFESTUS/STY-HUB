
import os

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .database import get_db
from .config import SESSION_SECRET
from .auth import read_session_token, password_fingerprint
from .models import (
    User,
    Product,
    Customer,
    Order,
    OrderItem,
    Payment,
    DocumentJob,
    TshirtOrder,
    Expense,
    Machine,
    Service,
    JobUpdate,
    AuditLog,
)

router = APIRouter()


# --------------------------------------------------
# ADMIN AUTHENTICATION
# --------------------------------------------------

# IMPORTANT:
# Set SESSION_COOKIE_NAME to the exact cookie name
# your existing login system uses.
SESSION_COOKIE_NAME = os.getenv("SESSION_COOKIE_NAME", "session")


def require_admin(
    request: Request,
    db: Session = Depends(get_db),
):
    if not SESSION_SECRET:
        raise HTTPException(
            status_code=500,
            detail="SESSION_SECRET is not configured."
        )

    token = request.cookies.get(SESSION_COOKIE_NAME)

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Please log in first."
        )

    session_data = read_session_token(token, SESSION_SECRET)

    if not session_data:
        raise HTTPException(
            status_code=401,
            detail="Your session is invalid or expired."
        )

    user_id, credential_version = session_data

    user = db.query(User).filter(User.id == user_id).first()

    if not user or not user.active:
        raise HTTPException(
            status_code=401,
            detail="Your account is inactive or unavailable."
        )

    if password_fingerprint(user.password_hash) != credential_version:
        raise HTTPException(
            status_code=401,
            detail="Your session is no longer valid. Please log in again."
        )

    if (user.role or "").lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only administrators can reset system data."
        )

    return user


# --------------------------------------------------
# SYSTEM RESET
# --------------------------------------------------

@router.post("/system-reset")
def reset_system_data(
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    try:
        # ------------------------------------------
        # 1. PRESERVE USER ACCOUNTS
        # ------------------------------------------
        # Customer records may be linked to user
        # accounts. Clear only that optional link
        # before deleting customers.
        db.query(User).filter(
            User.customer_id.isnot(None)
        ).update(
            {User.customer_id: None},
            synchronize_session=False
        )

        # ------------------------------------------
        # 2. DELETE JOB UPDATES
        # ------------------------------------------
        db.query(JobUpdate).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 3. DELETE DOCUMENT JOBS
        # ------------------------------------------
        db.query(DocumentJob).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 4. DELETE T-SHIRT ORDERS
        # ------------------------------------------
        db.query(TshirtOrder).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 5. DELETE PAYMENTS
        # ------------------------------------------
        db.query(Payment).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 6. DELETE ORDER ITEMS
        # ------------------------------------------
        db.query(OrderItem).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 7. DELETE ORDERS
        # ------------------------------------------
        db.query(Order).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 8. DELETE CUSTOMERS
        # ------------------------------------------
        db.query(Customer).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 9. DELETE PRODUCTS AND STOCK
        # ------------------------------------------
        db.query(Product).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 10. DELETE EXPENSES
        # ------------------------------------------
        db.query(Expense).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 11. DELETE MACHINES
        # ------------------------------------------
        db.query(Machine).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 12. DELETE SERVICES
        # ------------------------------------------
        db.query(Service).delete(
            synchronize_session=False
        )

        # ------------------------------------------
        # 13. DELETE AUDIT LOGS
        # ------------------------------------------
        db.query(AuditLog).delete(
            synchronize_session=False
        )

        # Commit all deletions together.
        db.commit()

        return {
            "success": True,
            "message": (
                "System data has been reset successfully. "
                "All user accounts, passwords and roles "
                "have been preserved."
            ),
            "reset_by": admin.email,
        }

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=(
                "System reset failed. "
                "No partial reset was committed."
            )
        )
