from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, require_admin
from app.models import (
    Package,
    PickupRecord,
    STATUS_PENDING,
    STATUS_PICKED,
    User,
)
from app.schemas import PackageCreate, PackageList, PackageOut

router = APIRouter(prefix="/packages", tags=["packages"])


@router.post("", response_model=PackageOut, status_code=201)
def create_package(
    data: PackageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    if db.query(Package).filter(Package.tracking_no == data.tracking_no).first():
        raise HTTPException(status_code=409, detail="运单号已存在")
    if db.query(Package).filter(Package.pickup_code == data.pickup_code).first():
        raise HTTPException(status_code=409, detail="取件码已存在")

    package = Package(
        tracking_no=data.tracking_no,
        pickup_code=data.pickup_code,
        customer_phone=data.customer_phone,
        remark=data.remark,
        status=STATUS_PENDING,
    )
    db.add(package)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="运单号或取件码已存在")

    db.refresh(package)
    return package


@router.get("", response_model=PackageList)
def list_packages(
    status: str | None = Query(default=None, description="待取/已取/滞留/已退回"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Package)
    if status:
        query = query.filter(Package.status == status)

    total = query.count()
    items = query.order_by(Package.id.desc()).offset((page - 1) * size).limit(size).all()
    return {"total": total, "items": items}


@router.post("/{package_id}/pickup", response_model=PackageOut)
def pickup_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # with_for_update: SELECT ... FOR UPDATE，锁住这一行，直到事务结束
    package = (
        db.query(Package)
        .filter(Package.id == package_id)
        .with_for_update()
        .first()
    )
    if package is None:
        raise HTTPException(status_code=404, detail="包裹不存在")
    if package.status != STATUS_PENDING:
        raise HTTPException(status_code=409, detail="包裹当前状态不可取件")

    package.status = STATUS_PICKED
    package.outbound_time = datetime.now()

    record = PickupRecord(
        package_id=package.id,
        operator_id=current_user.id,
    )
    db.add(record)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="该包裹已取件")

    db.refresh(package)
    return package
