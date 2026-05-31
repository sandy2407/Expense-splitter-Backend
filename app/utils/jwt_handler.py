# jwt token handle pana

from jose import jwt, JWTError
from datetime import datetime, timedelta


SECRET_KEY= "itachi"

ALG= "HS256"

# token create pana 

def create_access_token(data:dict):

    to_encode =data.copy()

    expire= datetime.utcnow() + timedelta(days=1)

    to_encode.update({
        "exp":expire
        })
    
    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALG
    )

    return encoded_jwt


# token verify pana

def verify_token(token:str):

    try:
        payload= jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALG]
        )
        
        return payload
    
    # if token is invalid or expired returns none
    except JWTError:

        return None