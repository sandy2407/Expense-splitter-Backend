import decimal
from operator import add
from tkinter import INSERT

from fastapi import APIRouter, Depends # api router and dependency import pana
from app.database import get_db
from app.schemas.auth_schemas import (RegisterSchema,LoginSchema
                                      ,GroupSchema,Addmembers,
                                      ExpenseSchema,SplitexpenseSchema
                                      ,SettleExpenseSchema
            ) #schemas import pana
from app.utils.auth_user import get_current_user # current user fetch pana
from app.utils.hash import (hash_password,verify_password) # password hash pana and verify pana
from app.utils.jwt_handler import (create_access_token) # jwt token create pana
from decimal import Decimal
from fastapi import Depends



router = APIRouter()


# register route

@router.post("/register") 
def register(user: RegisterSchema):

    db = get_db()

    cursor = db.cursor(dictionary=True)

    # check existing email
    cursor.execute(
        "SELECT * FROM users WHERE email=%s",
        (user.email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        return {
            "message":"Email already exists 😟"
        }

    # HASH PASSWORD
    hashed_pw = hash_password(user.password)

    query = """
    INSERT INTO users(
        username,
        email,
        password
    )
    VALUES(%s,%s,%s)
    """

    values = (
        user.username,
        user.email,
        hashed_pw
    )

    cursor.execute(query, values)

    db.commit()

    cursor.close()
    db.close()

    return {
        "message":"User registered successfully 😊"
    }

# login route

@router.post("/login")
def login(user:LoginSchema):

    db= get_db()

    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "select * from users WHERE email=%s",
        (user.email,)
    )

    existing_user = cursor.fetchone()
    
    if not existing_user:

        return{
            "message":" Invalid Email 😟"
        }
    
    password_correct = verify_password(
        user.password,existing_user['password']
        )
    
    if not password_correct:
        return{
            "message":"Incorrect password 😟"
        }
    
    token = create_access_token({
        "user_id": existing_user['id'],
        "email": existing_user['email']
    })

    cursor.close()
    db.close()

    return{
        "access_token":token,
        'token_type':'Bearer'
    }



# group create pana
@router.post("/create-group")
def create_group(group:GroupSchema, current_user =Depends(get_current_user)):

    db=get_db()

    cursor =db.cursor()
    
    sql="insert into groups_table(group_name,created_by) values(%s,%s)"

    values=(
        group.group_name,
        current_user['user_id']
    )
    cursor.execute(sql,values)
    
    # creator automatic ah group member ra ah add pana

    membersql="insert into group_members(group_id,user_id) values(%s,%s)"
    group_id = cursor.lastrowid
    values=(
        group_id,
        current_user['user_id']
    )
    cursor.execute(membersql,values)
    db.commit()
    cursor.close()
    db.close()

    return{
        "msg": "Group created successfully ☺️"
    }


# group la members add pana

@router.post("/groups/{group_id}/members")

def addmem(add:Addmembers,group_id:int, current_user =Depends(get_current_user)):

    db= get_db()

    cursor =db.cursor(dictionary=True)

    # group exist ah nu check pana
    cursor.execute ("select * from groups_table WHERE id= %s"
                    ,(group_id,)
                    )
    existing_group = cursor.fetchone()
    
    if not existing_group:
        return{
            "message":"Group not found 😟"
        }
    
    # user exist ah nu check pana
    cursor.execute("select * from users where id=%s",
                    (add.user_id,)
                    )
    existing_user = cursor.fetchone()

    if not existing_user:
        return{
            "message":"User not found 😟"
        }
    # existing member ah nu check pana
    cursor.execute("select * from group_members where group_id=%s and user_id=%s",
                    (group_id,add.user_id)
                    )

    existing_member = cursor.fetchone()

    if existing_member:
        if existing_group["created_by"] != current_user["user_id"]:
            return{
                "message":"Only group creator can add members 😟"
            }
        return{
            "message":"This User is already a member of this group 🙂"
        }
    
    # onwer only add grp members
    if existing_group["created_by"] != current_user["user_id"]:
        
        return {
        "message":"Only group creator can add members 😟"
    }


    sql="insert into group_members(group_id,user_id) values(%s,%s)"
    values=(
            group_id,
            add.user_id
        )
    cursor.execute(sql, values)
    db.commit()
    cursor.close()
    db.close()

    return{
            "message":"Member added successfully 😊"
        }



#expense create pana
# members check & count  pana
# expense split ah store pana
from decimal import Decimal
from fastapi import Depends

@router.post("/groups/{group_id}/expenses")
def expcre(
    exp: ExpenseSchema,
    group_id: int,
    current_user=Depends(get_current_user)
):

    db = get_db()
    cursor = db.cursor(dictionary=True)

    try:

        # Group exists check
        cursor.execute(
            """
            SELECT *
            FROM groups_table
            WHERE id=%s
            """,
            (group_id,)
        )

        existing_group = cursor.fetchone()

        if not existing_group:
            return {
                "message": "Group not found 😟"
            }

        # Current user member check
        cursor.execute(
            """
            SELECT *
            FROM group_members
            WHERE group_id=%s
            AND user_id=%s
            """,
            (
                group_id,
                current_user["user_id"]
            )
        )

        existing_member = cursor.fetchone()

        if not existing_member:
            return {
                "message": "You are not a member of this group 😟"
            }

        # Create Expense
        cursor.execute(
            """
            INSERT INTO expenses(
                group_id,
                title,
                total_amount,
                split_type,
                paid_by
            )
            VALUES(%s,%s,%s,%s,%s)
            """,
            (
                group_id,
                exp.title,
                exp.total_amount,
                "equal",
                current_user["user_id"]
            )
        )

        expense_id = cursor.lastrowid

        # Get Group Members
        cursor.execute(
            """
            SELECT user_id
            FROM group_members
            WHERE group_id=%s
            """,
            (group_id,)
        )

        members = cursor.fetchall()

        members_count = len(members)

        if members_count < 2:
            return {
                "message": "Not enough members to split expense 🙁"
            }

        # Calculate Share
        share = (
            Decimal(exp.total_amount)
            / Decimal(members_count)
        ).quantize(Decimal("0.01"))

        # Create expense_splits
        for member in members:

            # Skip payer
            if member["user_id"] == current_user["user_id"]:
                continue

            cursor.execute(
                """
                INSERT INTO expense_splits(
                expense_id,
                user_id,
                owed_to,
                amount_owed,
                amount_paid
                )
                VALUES(%s,%s,%s,%s,%s)""",
            (
                expense_id,
                member["user_id"],
                current_user["user_id"],
                share,
                0
            )
            )
            

        db.commit()

        return {
            "message": "Expense created and split successfully 😊",
            "expense_id": expense_id,
            "share_per_member": float(share)
        }

    except Exception as e:

        db.rollback()

        return {
            "message": str(e)
        }

    finally:

        cursor.close()
        db.close()
    