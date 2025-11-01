# from fastapi import FastAPI, APIRouter, HTTPException
# from dotenv import load_dotenv
# from starlette.middleware.cors import CORSMiddleware
# from motor.motor_asyncio import AsyncIOMotorClient
# import os
# import logging
# from pathlib import Path
# from pydantic import BaseModel, Field
# from typing import List, Optional
# import uuid
# from datetime import datetime, timezone
# from enum import Enum
# from contextlib import asynccontextmanager

# ROOT_DIR = Path(__file__).parent
# load_dotenv(ROOT_DIR / '.env')

# # MongoDB connection
# mongo_url = os.environ['MONGO_URL']
# client = AsyncIOMotorClient(mongo_url)
# db = client[os.environ['DB_NAME']]

# # Create the main app
# app = FastAPI(title="Electricity Billing System")

# # Create a router with the /api prefix
# api_router = APIRouter(prefix="/api")

# # Enums
# class FloorType(str, Enum):
#     GROUND = "ground"
#     FIRST = "first"
#     SECOND = "second"
#     THIRD = "third"

# # Pydantic Models
# class MeterReading(BaseModel):
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     billing_period_start: str  # "2025-07-02" format
#     billing_period_end: str    # "2025-08-01" format
    
#     # Ground + First Floor Meters
#     main_meter_gf_initial: int
#     main_meter_gf_final: int
#     sub_meter_ground_initial: int
#     sub_meter_ground_final: int
    
#     # 2nd + 3rd Floor Meters
#     main_meter_23_initial: int
#     main_meter_23_final: int
#     sub_meter_third_initial: int
#     sub_meter_third_final: int
    
#     # Charges
#     per_unit_charge: float = 6.0
#     water_charges: float = 200.0
    
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# class MeterReadingCreate(BaseModel):
#     billing_period_start: str
#     billing_period_end: str
#     main_meter_gf_initial: int
#     main_meter_gf_final: int
#     sub_meter_ground_initial: int
#     sub_meter_ground_final: int
#     main_meter_23_initial: int
#     main_meter_23_final: int
#     sub_meter_third_initial: int
#     sub_meter_third_final: int
#     per_unit_charge: float = 6.0
#     water_charges: float = 200.0

# class FloorCalculation(BaseModel):
#     floor: FloorType
#     units_consumed: int
#     per_unit_charge: float
#     electricity_bill: float
#     water_charges: float
#     total_amount: float

# class BillingCalculation(BaseModel):
#     id: str
#     billing_period_start: str
#     billing_period_end: str
#     ground_floor: FloorCalculation
#     first_floor: FloorCalculation
#     second_floor: FloorCalculation
#     third_floor: FloorCalculation
#     total_electricity_bill: float
#     total_water_charges: float
#     grand_total: float

# # Helper function to calculate floor consumptions
# def calculate_floor_consumptions(reading: MeterReading) -> BillingCalculation:
#     # Calculate units for each floor
#     main_gf_total = reading.main_meter_gf_final - reading.main_meter_gf_initial
#     ground_units = reading.sub_meter_ground_final - reading.sub_meter_ground_initial
#     first_units = main_gf_total - ground_units
    
#     main_23_total = reading.main_meter_23_final - reading.main_meter_23_initial
#     third_units = reading.sub_meter_third_final - reading.sub_meter_third_initial
#     second_units = main_23_total - third_units
    
#     # Calculate costs for each floor
#     floors = [
#         ("ground", ground_units),
#         ("first", first_units),
#         ("second", second_units),
#         ("third", third_units)
#     ]
    
#     floor_calculations = {}
#     total_electricity = 0
    
#     for floor_name, units in floors:
#         electricity_bill = units * reading.per_unit_charge
#         total_amount = electricity_bill + reading.water_charges
        
#         floor_calculations[f"{floor_name}_floor"] = FloorCalculation(
#             floor=floor_name,
#             units_consumed=units,
#             per_unit_charge=reading.per_unit_charge,
#             electricity_bill=electricity_bill,
#             water_charges=reading.water_charges,
#             total_amount=total_amount
#         )
#         total_electricity += electricity_bill
    
#     return BillingCalculation(
#         id=reading.id,
#         billing_period_start=reading.billing_period_start,
#         billing_period_end=reading.billing_period_end,
#         **floor_calculations,
#         total_electricity_bill=total_electricity,
#         total_water_charges=reading.water_charges * 4,  # 4 floors
#         grand_total=total_electricity + (reading.water_charges * 4)
#     )

# # API Routes
# @api_router.get("/")
# async def root():
#     return {"message": "Electricity Billing System API"}

# @api_router.post("/readings", response_model=MeterReading)
# async def create_meter_reading(reading_data: MeterReadingCreate):
#     """
#     Create a new meter reading entry
#     """
#     reading_dict = reading_data.dict()
#     reading = MeterReading(**reading_dict)
    
#     # Check if reading for this period already exists
#     existing = await db.meter_readings.find_one({
#         "billing_period_start": reading.billing_period_start,
#         "billing_period_end": reading.billing_period_end
#     })
    
#     if existing:
#         raise HTTPException(status_code=400, detail="Reading for this billing period already exists")
    
#     await db.meter_readings.insert_one(reading.dict())
#     return reading

# @api_router.get("/readings", response_model=List[MeterReading])
# async def get_all_readings():
#     """
#     Get all meter readings
#     """
#     readings = await db.meter_readings.find().sort("billing_period_start", -1).to_list(100)
#     return [MeterReading(**reading) for reading in readings]

# @api_router.get("/readings/{reading_id}", response_model=MeterReading)
# async def get_reading(reading_id: str):
#     """
#     Get a specific meter reading by ID
#     """
#     reading = await db.meter_readings.find_one({"id": reading_id})
#     if not reading:
#         raise HTTPException(status_code=404, detail="Reading not found")
#     return MeterReading(**reading)

# @api_router.get("/readings/latest/initial-values")
# async def get_latest_final_readings():
#     """
#     Get the latest final readings to use as initial values for next entry
#     """
#     latest = await db.meter_readings.find().sort("billing_period_start", -1).limit(1).to_list(1)
    
#     if not latest:
#         # Return default initial values for first entry
#         return {
#             "main_meter_gf_initial": 0,
#             "sub_meter_ground_initial": 0,
#             "main_meter_23_initial": 0,
#             "sub_meter_third_initial": 0
#         }
    
#     reading = latest[0]
#     return {
#         "main_meter_gf_initial": reading["main_meter_gf_final"],
#         "sub_meter_ground_initial": reading["sub_meter_ground_final"],
#         "main_meter_23_initial": reading["main_meter_23_final"],
#         "sub_meter_third_initial": reading["sub_meter_third_final"]
#     }

# @api_router.get("/calculations/{reading_id}", response_model=BillingCalculation)
# async def get_calculation(reading_id: str):
#     """
#     Get calculated billing for a specific reading
#     """
#     reading = await db.meter_readings.find_one({"id": reading_id})
#     if not reading:
#         raise HTTPException(status_code=404, detail="Reading not found")
    
#     reading_obj = MeterReading(**reading)
#     return calculate_floor_consumptions(reading_obj)

# @api_router.get("/calculations/{reading_id}/floor/{floor}", response_model=FloorCalculation)
# async def get_floor_calculation(reading_id: str, floor: FloorType):
#     """
#     Get calculation for a specific floor
#     """
#     calculation = await get_calculation(reading_id)
#     floor_attr = f"{floor.value}_floor"
#     return getattr(calculation, floor_attr)

# # Include the router in the main app
# app.include_router(api_router)

# app.add_middleware(
#     CORSMiddleware,
#     allow_credentials=True,
#     allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Configure logging
# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
# )
# logger = logging.getLogger(__name__)

# # @app.on_event("shutdown")
# # async def shutdown_db_client():
# #     client.close()


# # ----------------------------------------
# # Modern FastAPI lifespan event handling
# # ----------------------------------------
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # --- Startup logic ---
#     try:
#         logger.info("Connecting to MongoDB...")
#         # You can perform a test ping here if needed
#         await client.server_info()
#         logger.info("MongoDB connection successful.")
#     except Exception as e:
#         logger.error(f"Failed to connect to MongoDB: {e}")

#     yield  # The app runs while paused here

#     # --- Shutdown logic ---
#     logger.info("Shutting down MongoDB connection...")
#     client.close()
#     logger.info("Server shutdown complete.")

# # Initialize FastAPI app with lifespan handler
# app = FastAPI(title="Electricity Billing System", lifespan=lifespan)

# # Attach router and middleware again after redefining app
# app.include_router(api_router)

# app.add_middleware(
#     CORSMiddleware,
#     allow_credentials=True,
#     allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
#     allow_methods=["*"],
#     allow_headers=["*"],
# )




from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="Electricity Billing System")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class FloorType(str, Enum):
    GROUND = "ground"
    FIRST = "first"
    SECOND = "second"
    THIRD = "third"

# Pydantic Models
class MeterReading(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    billing_period_start: str  # "2025-07-02" format
    billing_period_end: str    # "2025-08-01" format
    
    # Ground + First Floor Meters
    main_meter_gf_initial: int
    main_meter_gf_final: int
    sub_meter_ground_initial: int
    sub_meter_ground_final: int
    
    # 2nd + 3rd Floor Meters
    main_meter_23_initial: int
    main_meter_23_final: int
    sub_meter_third_initial: int
    sub_meter_third_final: int
    
    # Charges
    per_unit_charge: float = 6.0
    water_charges: float = 200.0
    
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MeterReadingCreate(BaseModel):
    billing_period_start: str
    billing_period_end: str
    main_meter_gf_initial: int
    main_meter_gf_final: int
    sub_meter_ground_initial: int
    sub_meter_ground_final: int
    main_meter_23_initial: int
    main_meter_23_final: int
    sub_meter_third_initial: int
    sub_meter_third_final: int
    per_unit_charge: float = 6.0
    water_charges: float = 200.0

class FloorCalculation(BaseModel):
    floor: FloorType
    units_consumed: int
    per_unit_charge: float
    electricity_bill: float
    water_charges: float
    total_amount: float

class BillingCalculation(BaseModel):
    id: str
    billing_period_start: str
    billing_period_end: str
    ground_floor: FloorCalculation
    first_floor: FloorCalculation
    second_floor: FloorCalculation
    third_floor: FloorCalculation
    total_electricity_bill: float
    total_water_charges: float
    grand_total: float

# Helper function to calculate floor consumptions
def calculate_floor_consumptions(reading: MeterReading) -> BillingCalculation:
    # Calculate units for each floor
    main_gf_total = reading.main_meter_gf_final - reading.main_meter_gf_initial
    ground_units = reading.sub_meter_ground_final - reading.sub_meter_ground_initial
    first_units = main_gf_total - ground_units
    
    main_23_total = reading.main_meter_23_final - reading.main_meter_23_initial
    third_units = reading.sub_meter_third_final - reading.sub_meter_third_initial
    second_units = main_23_total - third_units
    
    # Calculate costs for each floor
    floors = [
        ("ground", ground_units),
        ("first", first_units),
        ("second", second_units),
        ("third", third_units)
    ]
    
    floor_calculations = {}
    total_electricity = 0
    
    for floor_name, units in floors:
        electricity_bill = units * reading.per_unit_charge
        total_amount = electricity_bill + reading.water_charges
        
        floor_calculations[f"{floor_name}_floor"] = FloorCalculation(
            floor=floor_name,
            units_consumed=units,
            per_unit_charge=reading.per_unit_charge,
            electricity_bill=electricity_bill,
            water_charges=reading.water_charges,
            total_amount=total_amount
        )
        total_electricity += electricity_bill
    
    return BillingCalculation(
        id=reading.id,
        billing_period_start=reading.billing_period_start,
        billing_period_end=reading.billing_period_end,
        **floor_calculations,
        total_electricity_bill=total_electricity,
        total_water_charges=reading.water_charges * 4,  # 4 floors
        grand_total=total_electricity + (reading.water_charges * 4)
    )

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Electricity Billing System API"}

@api_router.post("/readings", response_model=MeterReading)
async def create_meter_reading(reading_data: MeterReadingCreate):
    """
    Create a new meter reading entry
    """
    reading_dict = reading_data.dict()
    reading = MeterReading(**reading_dict)
    
    # Check if reading for this period already exists
    existing = await db.meter_readings.find_one({
        "billing_period_start": reading.billing_period_start,
        "billing_period_end": reading.billing_period_end
    })
    
    if existing:
        raise HTTPException(status_code=400, detail="Reading for this billing period already exists")
    
    await db.meter_readings.insert_one(reading.dict())
    return reading

@api_router.get("/readings", response_model=List[MeterReading])
async def get_all_readings():
    """
    Get all meter readings
    """
    readings = await db.meter_readings.find().sort("billing_period_start", -1).to_list(100)
    return [MeterReading(**reading) for reading in readings]

@api_router.get("/readings/{reading_id}", response_model=MeterReading)
async def get_reading(reading_id: str):
    """
    Get a specific meter reading by ID
    """
    reading = await db.meter_readings.find_one({"id": reading_id})
    if not reading:
        raise HTTPException(status_code=404, detail="Reading not found")
    return MeterReading(**reading)

@api_router.get("/readings/latest/initial-values")
async def get_latest_final_readings():
    """
    Get the latest final readings to use as initial values for next entry
    """
    latest = await db.meter_readings.find().sort("billing_period_start", -1).limit(1).to_list(1)
    
    if not latest:
        # Return default initial values for first entry
        return {
            "main_meter_gf_initial": 0,
            "sub_meter_ground_initial": 0,
            "main_meter_23_initial": 0,
            "sub_meter_third_initial": 0
        }
    
    reading = latest[0]
    return {
        "main_meter_gf_initial": reading["main_meter_gf_final"],
        "sub_meter_ground_initial": reading["sub_meter_ground_final"],
        "main_meter_23_initial": reading["main_meter_23_final"],
        "sub_meter_third_initial": reading["sub_meter_third_final"]
    }

@api_router.get("/calculations/{reading_id}", response_model=BillingCalculation)
async def get_calculation(reading_id: str):
    """
    Get calculated billing for a specific reading
    """
    reading = await db.meter_readings.find_one({"id": reading_id})
    if not reading:
        raise HTTPException(status_code=404, detail="Reading not found")
    
    reading_obj = MeterReading(**reading)
    return calculate_floor_consumptions(reading_obj)

@api_router.get("/calculations/{reading_id}/floor/{floor}", response_model=FloorCalculation)
async def get_floor_calculation(reading_id: str, floor: FloorType):
    """
    Get calculation for a specific floor
    """
    calculation = await get_calculation(reading_id)
    floor_attr = f"{floor.value}_floor"
    return getattr(calculation, floor_attr)

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
