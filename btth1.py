from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

carriers = [
    {
        "id": 1,
        "code": "GHN",
        "name": "Giao Hang Nhanh",
        "max_weight_capacity": 5000,
        "status": "ACTIVE"
    },
    {
        "id": 2,
        "code": "GHTK",
        "name": "Giao Hang Tiet Kiem",
        "max_weight_capacity": 3000,
        "status": "ACTIVE"
    },
    {
        "id": 3,
        "code": "VTP",
        "name": "Viettel Post",
        "max_weight_capacity": 10000,
        "status": "SUSPENDED"
    }
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]


class Carrier(BaseModel):
    code: str
    name: str
    max_weight_capacity: int
    status: str


class Shipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int
    dispatch_date: str
    shift: str


@app.post("/carriers", status_code=status.HTTP_201_CREATED)
def create_carrier(carrier: Carrier):

    for c in carriers:
        if c["code"].lower() == carrier.code.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrier code already exists"
            )

    if len(carrier.name.strip()) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name must be at least 3 characters"
        )

    if carrier.max_weight_capacity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Max weight capacity must be greater than 0"
        )

    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status"
        )

    new_carrier = carrier.model_dump()
    new_carrier["id"] = len(carriers) + 1
    carriers.append(new_carrier)

    return new_carrier


@app.get("/carriers")
def get_carriers(keyword: str = None,
                 status: str = None,
                 min_weight: int = None):

    result = carriers

    if keyword:
        result = [
            c for c in result
            if keyword.lower() in c["code"].lower()
            or keyword.lower() in c["name"].lower()
        ]

    if status:
        result = [
            c for c in result
            if c["status"] == status
        ]

    if min_weight:
        result = [
            c for c in result
            if c["max_weight_capacity"] >= min_weight
        ]

    return result


@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):

    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Carrier not found"
    )


@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, updated: Carrier):

    for c in carriers:
        if c["id"] != carrier_id and c["code"].lower() == updated.code.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrier code already exists"
            )

    if len(updated.name.strip()) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name must be at least 3 characters"
        )

    if updated.max_weight_capacity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Max weight capacity must be greater than 0"
        )

    if updated.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status"
        )

    for carrier in carriers:
        if carrier["id"] == carrier_id:
            carrier.update(updated.model_dump())
            return carrier

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Carrier not found"
    )


@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):

    for carrier in carriers:
        if carrier["id"] == carrier_id:
            carriers.remove(carrier)
            return {"message": "Carrier deleted successfully"}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Carrier not found"
    )


@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(shipment: Shipment):

    carrier = None

    for c in carriers:
        if c["id"] == shipment.carrier_id:
            carrier = c
            break

    if carrier is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carrier not found"
        )

    if carrier["status"] != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Carrier is not active"
        )

    if shipment.total_weight <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Total weight must be greater than 0"
        )

    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Total weight exceeds carrier capacity"
        )

    if shipment.shift not in ["MORNING", "AFTERNOON", "NIGHT"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid shift"
        )

    for s in shipments:
        if (
            s["carrier_id"] == shipment.carrier_id
            and s["dispatch_date"] == shipment.dispatch_date
            and s["shift"] == shipment.shift
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrier already has a shipment in this shift"
            )

    new_shipment = shipment.model_dump()
    new_shipment["id"] = len(shipments) + 1
    shipments.append(new_shipment)

    return new_shipment


@app.get("/shipments")
def get_shipments():
    return shipments