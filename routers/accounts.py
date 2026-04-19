from fastapi import APIRouter, Depends, HTTPException
from schema import AccountSchema, DriverSchema, RideSchema
from models import AccountModel, otpModel, DriverModel, DriverStatusModel, RideModel, RideStatusModel
from sqlalchemy.orm import Session
from database import get_db, r
from enums import Role, Gender, Verification, status
from datetime import datetime, timezone, timedelta
import json
import jwt
from celery_app import delete_id

#Authpart
import os
import secrets
from pwdlib import PasswordHash
from fastapi.security import OAuth2PasswordBearer
from dotenv import load_dotenv
load_dotenv()

out_scheme=OAuth2PasswordBearer(tokenUrl="login-verify")

def get_current_user(token: str=Depends(out_scheme)):
    secret_key = os.getenv("SECRET_KEY")
    algorithm_used = ["HS256"]
    try:
        decode_payload=jwt.decode(token,secret_key,algorithm_used)
        return decode_payload
    
    
    except Exception as e:
        raise HTTPException (status_code=401,detail=f"Invalid token{e}")



router=APIRouter()

@router.get("/")
def home():
    return "Hello Guys"

@router.post("/register")
def register(account: AccountModel,db:Session=Depends(get_db)):
    if db.query(AccountSchema).filter(AccountSchema.email==account.email).first():
        raise HTTPException(status_code=409,detail="Email already added. Please login")
    if db.query(AccountSchema).filter(AccountSchema.mobile==account.mobile).first():
        raise HTTPException(status_code=409,detail="Number already added. Please login")
    #new_user=AccountSchema(name=account.name,email=account.email,gender=account.gender,role=Role.USER,created_at=datetime.now(timezone.utc),mobile=account.mobile)
    otp=''.join(str(secrets.randbelow(10)) for i in range(6))
    print(f"free ka otp{otp}")
    hashvar=PasswordHash.recommended()
    otp_hash=hashvar.hash(otp)
    new_user={"name":account.name,"email":account.email,"gender":account.gender.value,"role":Role.USER.value,"created_at":datetime.now(timezone.utc).isoformat(),"mobile":account.mobile,"otp":otp_hash}
    r.set(f"Number:{account.mobile}",json.dumps(new_user),ex=180)
    return otp
@router.post("/verify-otp")
def verify_register(otp_registration:otpModel, db:Session=Depends(get_db)):
    num=r.get(f"Number:{otp_registration.mobile}")
    if num is not None:
        detail=json.loads(num)
        otp_hash=detail["otp"]
        hashvar=PasswordHash.recommended()
        if hashvar.verify(otp_registration.otp,otp_hash):
            new_user=AccountSchema(name=detail["name"],email=detail["email"],mobile=detail["mobile"],gender=Gender(detail["gender"]),role=Role(detail["role"]),created_at=detail["created_at"])
            db.add(new_user)
            db.commit()
            r.delete(f"Number:{otp_registration.mobile}")
            return "Your profile created"
        else:
            raise HTTPException(status_code=401,detail= "Wrong otp")
    else:
        raise HTTPException(status_code=404,detail= "The otp expired or was not genrated")
    
@router.post("/login")
def login(otp_model:otpModel,db:Session=Depends(get_db)):
    try:

        user=db.query(AccountSchema).filter(otp_model.mobile==AccountSchema.mobile).one()
    except:
        raise HTTPException(status_code=409,detail="User does not exist.Please Register.")
    # hashvar=PasswordHash.recommended()
    otp=''.join(str(secrets.randbelow(10)) for i in range(6))
    print(f"Login ka otp le: {otp}")
    hashvar=PasswordHash.recommended()
    otp_hash=hashvar.hash(otp)
    
    payload={
            "id":user.id,
            "name":user.name,
            "gender":user.gender.value,
            "role":user.role.value,
            "mobile":user.mobile,
            "exp": (datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat(),
            "iat": (datetime.now(timezone.utc)).isoformat(),
            "iss":"Nikhil Sharma",
            "otp": otp_hash
            }
    r.set(f"Number:{user.mobile}",json.dumps(payload),ex=180)
    return otp
   
    
    
@router.post("/login-verify")
def login_verify(otp_model:otpModel):
    num=r.get(f"Number:{otp_model.mobile}")
    if num is not None:
        data=json.loads(num)
        hashvar=PasswordHash.recommended()

        if hashvar.verify(otp_model.otp,data["otp"]):
            key=os.getenv("SECRET_KEY")
            algo="HS256"
            payload={
            "id":data["id"],
            "name":data["name"],
            "gender":data["gender"],
            "exp": datetime.fromisoformat(data["exp"]),
            "role":data["role"],
            "mobile":data["mobile"],
            "iat": datetime.fromisoformat(data["iat"]),
            "iss":data["iss"]
            }
            encoded_jwt=jwt.encode(payload,key,algorithm=algo)
            return {"access_token": encoded_jwt, "token_type": "bearer"}
        else:
            raise HTTPException(status_code=401,detail="Wrong Password")
@router.post("/driver-reg")
def driver_reg(driver_model:DriverModel,currentuser=Depends(get_current_user),db: Session=Depends(get_db)):
    new_driver=DriverSchema(car_number=driver_model.car_number,govt_id=driver_model.govt_id,account_id=currentuser["id"],Verification_status=Verification.PENDING)
    db.add(new_driver)
    db.commit()
    return "Profile submitted for validation"

@router.get("/drivers")
def get_driver(db: Session = Depends(get_db)):
    return db.query(DriverSchema).all()
 
@router.get("/users")
def getusers(db: Session = Depends(get_db)):
    return db.query(AccountSchema).all()

@router.get("/admin/drivers/pending")
def getpendingdrivers(db: Session=Depends(get_db),current_user=Depends(get_current_user)):
    if current_user["role"]==Role.ADMIN.value:
        return db.query(DriverSchema).filter(DriverSchema.Verification_status==Verification.PENDING ).all()
    else:
        raise HTTPException(status_code=403,detail=f"{current_user["role"]} is not allowed to view this page")
    
@router.patch("/admin/drivers/{driver_id}/status")
def updatestatus(driver_status: DriverStatusModel,driver_id:int, db: Session=Depends(get_db),current_user=Depends(get_current_user)):
    if current_user["role"]==Role.ADMIN.value:
        try:
            entry_driver=db.query(DriverSchema).filter(DriverSchema.id==driver_id).one()
        except:
            raise HTTPException(status_code=404,detail="The user with this id not found")
        
        entry_driver.Verification_status=Verification(driver_status.Verification_status.value)
        db.commit()
        account_id=entry_driver.account_id
        entry_account=db.query(AccountSchema).filter(AccountSchema.id==account_id).one()
        if(entry_driver.Verification_status==Verification.APPROVED):
            entry_account.role=Role.DRIVER
            db.commit()
        if(entry_driver.Verification_status==Verification.REJECTED):
            id=entry_driver.id
            # delete_id.delay(id)
            delete_id.apply_async(args=[id],countdown=180)
            db.delete(entry_driver)
            print("i came here")
        return "Status Updated"
        
    else:
        raise HTTPException(status_code=403,detail=f"{current_user["role"]} is not allowed to view this page")

@router.post("/ride-booking")
def ridebooking(Ride_model: RideModel,db: Session=Depends(get_db),current_user=Depends(get_current_user)):
    if current_user["role"] !=Role.ADMIN.value:
        new_ride=RideSchema(user_id=current_user["id"],source=Ride_model.source,destination=Ride_model.destination,requested_at=datetime.now(timezone.utc),status=status.REQUESTED,price="00")
        db.add(new_ride)
        db.commit()
        return "Ride requested"
    else:
        raise HTTPException(status_code=403,detail="Admin is restricted for now.")

@router.get("/all_ride")
def getusers(db: Session = Depends(get_db)):
    return db.query(RideSchema).all()

@router.patch("/ride-accept/{ride_id}")
def rideaccepted(ride_id:int,Ride_model: RideStatusModel,db: Session=Depends(get_db),current_user=Depends(get_current_user)):
    if current_user["role"]==Role.DRIVER.value:
        try:
            Ride=db.query(RideSchema).filter(RideSchema.id==ride_id).one()
        except:
            raise HTTPException(status_code=404,detail="Ride not found.")

        print(Ride.status, status.REQUESTED.value)
        print(Ride_model.status, status.ACCEPTED)
        if (Ride.status== status.REQUESTED or Ride.status== status.CANCELLED ) and Ride_model.status==status.ACCEPTED:
            Ride.status=status(Ride_model.status)
            Ride.driver_id=current_user["id"]
            Ride.accepted_at=datetime.now(timezone.utc)
            db.commit()
            return "Ride accepted"
         
        print(current_user["id"])
        print(Ride.driver_id)
        if Ride.status== status.ACCEPTED and Ride_model.status==status.CANCELLED and current_user["id"]== Ride.driver_id :
            Ride.status=status(Ride_model.status)
            Ride.driver_id=None
            Ride.cancelled_at=datetime.now(timezone.utc)
            db.commit()
            return "Ride cancelled"
        elif Ride.status== status.ACCEPTED and Ride_model.status==status.CANCELLED and current_user["id"]!= Ride.driver_id :
            raise HTTPException(status_code=403,detail="you can not cancel this ride.")
        elif Ride.status== status.ACCEPTED or Ride.status== status.COMPLETED:
            raise HTTPException(status_code=403,detail="Ride is not avilable avilable anymore")
        
        else:
            raise HTTPException(status_code=403,detail="Some weird error")
        
    else:
        raise HTTPException(status_code=403,detail="Only Driver can accept ride.")
    
@router.patch("/ride-start/{ride_id}")
def ridestart(ride_id:int,Ride_model: RideStatusModel,db: Session=Depends(get_db),current_user=Depends(get_current_user)):
    try:
        Ride=db.query(RideSchema).filter(RideSchema.id==ride_id).one()        
    except:
        raise HTTPException(status_code=401,detail="This ride does not exist.")
    
    if(current_user["id"]==Ride.driver_id):
        if Ride_model.status== status.STARTED and Ride.status==status.ACCEPTED:
            Ride.status=status.STARTED
            Ride.started_at=datetime.now(timezone.utc)
            db.commit()
            return "Ride Started"
        else:
            raise HTTPException(status_code=409,detail="This opertion is not allowed here.")
    else:
        raise HTTPException(status_code=403,detail="This opertion is not allowed by this user.")
    
@router.patch("/ride-complete/{ride_id}")
def ridecomplete(ride_id:int,Ride_model: RideStatusModel,db: Session=Depends(get_db),current_user=Depends(get_current_user)):
    try:
        Ride=db.query(RideSchema).filter(RideSchema.id==ride_id).one()        
    except:
        raise HTTPException(status_code=401,detail="This ride does not exist.")
    
    if(current_user["id"]==Ride.driver_id):
        if Ride_model.status== status.COMPLETED and Ride.status==status.STARTED:
            Ride.status=status.COMPLETED
            Ride.completed_at=datetime.now(timezone.utc)
            db.commit()
            return "Ride Completed"
        else:
            raise HTTPException(status_code=409,detail="This opertion is not allowed here.")
    else:
        raise HTTPException(status_code=403,detail="This opertion is not allowed by this user.")

@router.patch("/ride-usercancel/{ride_id}")
def ridecanceluser(ride_id:int,Ride_model: RideStatusModel,db: Session=Depends(get_db),current_user=Depends(get_current_user)):
    try:
        Ride=db.query(RideSchema).filter(RideSchema.id==ride_id).one()        
    except:
        raise HTTPException(status_code=401,detail="This ride does not exist.")
    
    if(current_user["id"]==Ride.user_id):
        if ( Ride.status==status.REQUESTED or Ride.status==status.ACCEPTED) and Ride_model.status== status.USERCANCELLED :
            Ride.status=status.USERCANCELLED
            Ride.cancelled_at=datetime.now(timezone.utc)
            db.commit()
            return "Ride Cancelled"
        else:
            raise HTTPException(status_code=409,detail="This opertion is not allowed here.")
    else:
        raise HTTPException(status_code=403,detail="This opertion is not allowed by this user.")










 

    




     
 

#uvicorn accounts:app --reload