from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal
from enums import Gender, Role, Verification, status
class AccountModel(BaseModel):
    name: str
    email: str
    mobile:str
    gender: Gender
    

class DriverModel(BaseModel):
    
    car_number: str
    govt_id: str
class DriverStatusModel(BaseModel):
    Verification_status: Verification
    
class otpModel(BaseModel):
    mobile:str
    otp:str

class RideModel(BaseModel):
    #id: int
    #user_id:int
    #driver_id:int 
    source: str
    destination:str
    #price:Decimal  
    #status: status
    #requested_at:datetime
    #accepted_at:datetime
    #started_at:datetime
    #completed_at:datetime

class RideStatusModel(BaseModel):
    status: status
    # cancelled_at:datetime
    # accepted_at:datetime

     
class OtpModel(BaseModel):
    id: int
    account_id :int
    otphash:str
    expiry:datetime
    used:bool




    
    




