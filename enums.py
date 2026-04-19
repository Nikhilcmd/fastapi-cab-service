import enum

class Gender(enum.Enum):
    MALE="male"
    FEMALE="female"

class Role(enum.Enum):
    ADMIN="admin"
    USER="user"
    DRIVER="driver"

class Verification(enum.Enum):  
    PENDING="pending"
    APPROVED="approved"
    REJECTED="rejected"
class status(enum.Enum):
    REQUESTED="requested"
    ACCEPTED="accepted"
    CANCELLED="cancelled"
    USERCANCELLED="usercancelled"
    COMPLETED="completed"
    STARTED="started"