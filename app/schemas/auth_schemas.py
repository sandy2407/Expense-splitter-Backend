# email validate pana

import decimal

from pydantic import BaseModel, EmailStr
from decimal import Decimal


class RegisterSchema(BaseModel):

    username: str
    email: EmailStr
    password: str

class LoginSchema(BaseModel):

    email: EmailStr
    password: str
    

# groups module 

class GroupSchema(BaseModel): # create
    group_name:str


class Addmembers(BaseModel): # add members to group
    user_id:int


# expense module

class ExpenseSchema(BaseModel): # create expense
    group_id:int
    title:str
    total_amount:decimal.Decimal


#expense split 
class SplitexpenseSchema(BaseModel):
    expense_id:int
    user_id:int
    amount_owed:decimal.Decimal


class SettleExpenseSchema(BaseModel):
    expense_id:int
    user_id:int
    amount:decimal.Decimal
    method:str
    