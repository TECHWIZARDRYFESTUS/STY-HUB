
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .database import get_db
from .models import (
    Product,
    Customer,
    Service,
    Machine,
    Expense,
    DocumentJob,
    TshirtOrder,
    AuditLog,
    Order,
    Payment,
)

# Import your existing admin authentication dependency.
# If your project uses a different dependency, replace this after checking auth.py.
from .auth import require_admin

router = APIRouter()


DELETE_MODELS = {
    "products": Product,
    "services": Service,
    "machines": Machine,
    "expenses": Expense,
    "document-jobs": DocumentJob,
    "tshirt-orders": TshirtOrder,
    "customers": Customer,
}


@router.delete("/{resource}/{record_id}")
def delete_record(
    resource: str,
    record_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    model = DELETE_MODELS.get(resource)

    if model is None:
        raise HTTPException(
            status_code=404,
            detail="This record type cannot be deleted."
        )

    record = db.query(model).filter(model.id == record_id).first()

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Record not found."
        )

    # Protect customers who have orders or other linked records.
    if resource == "customers":
        has_orders = db.query(Order).filter(
            Order.customer_id == record_id
        ).first()

        if has_orders:
            raise HTTPException(
                status_code=409,
                detail="Cannot delete this customer because they have orders."
            )

        has_documents = db.query(DocumentJob).filter(
            DocumentJob.customer_id == record_id
        ).first()

        if has_documents:
            raise HTTPException(
                status_code=409,
                detail="Cannot delete this customer because they have document jobs."
            )

        has_tshirt_orders = db.query(TshirtOrder).filter(
            TshirtOrder.customer_id == record_id
        ).first()

        if has_tshirt_orders:
            raise HTTPException(
                status_code=409,
                detail="Cannot delete this customer because they have T-shirt orders."
            )

    # Save an audit record before deleting.
    try:
        description = getattr(record, "name", None)
        if not description:
            description = getattr(record, "description", None)
        if not description:
            description = f"Record ID {record_id}"

        db.add(
            AuditLog(
                action=f"DELETE_{resource.upper()}",
                details=f"Admin deleted {resource}: {description}, ID: {record_id}"
            )
        )

        db.delete(record)
        db.commit()

        return {
            "success": True,
            "message": f"{resource} record deleted successfully."
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This record is linked to other records and cannot be deleted."
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Deletion failed. No changes were saved."
        )
