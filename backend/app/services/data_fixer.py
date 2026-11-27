import re
def mask_tc(tc):
    tc = str(tc)
    masked = tc[:3] + "******" + tc[-2:]
    return masked

def PhoneNumberCleaner(phoneNumber):
    phoneNumber=str(phoneNo)
    if phoneNumber is " ":
        return " "
    
    init_point=phoneNo.startswith("0")
    if init_point == "0":
        phoneNo="+9"+phoneNo
    elif phoneNo[0] in str(list(range(1,10))):
        phoneNo="+90"+phoneNo
    
    return phoneNo

def DataCleaner(data):
    if isinstance(data,str):
        data.capitalize(data.lower())
    return data
