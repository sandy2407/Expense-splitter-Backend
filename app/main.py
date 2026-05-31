from cmath import exp
from enum import member
from decimal import Decimal
from tkinter import ON
from fastapi import APIRouter, Depends
from fastapi import FastAPI
from app.database import get_db
from pydantic import BaseModel
from app.routers import expenses
from app.routers.auth import router as auth_router # auth router import pana
from fastapi import Depends # dependency ya import pana
from app.schemas.auth_schemas import ExpenseSchema, SplitexpenseSchema
from app.utils.auth_user import get_current_user

app=FastAPI()

app.include_router(auth_router) # auth router include pana

@app.get("/")
def read_root():
    return{
        "msg": "Expense splitter backend running"
    }

@app.get("/test-db")
def test_db():

    db = get_db()

    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users")

    data = cursor.fetchall()

    cursor.close()
    db.close()

    return data

# current user profile route create pana 
@app.get("/profile")
def proile(
    current_user: dict = Depends(get_current_user)
):
    return current_user



# group ah retrieve pana
@app.get("/groups")
def grup(
    current_user: dict = Depends(get_current_user)
):
    db =get_db()

    cursor = db.cursor(dictionary=True)

    sql = """
        SELECT
        g.id,
        g.group_name,
        g.created_by
        FROM groups_table g
        JOIN group_members gm
        ON g.id = gm.group_id
        WHERE gm.user_id = %s
    """
    
    values = (current_user['user_id'],)
    
    cursor.execute(sql, values)
    
    groups = cursor.fetchall()
    
    cursor.close()
    db.close()
    
    return groups



# group members retrieve pana
@app.get("/groups/{group_id}/members")
def grpmem(
    group_id: int,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()

    cursor = db.cursor(dictionary=True)
    
    # current member exist ah nu check pana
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

    member = cursor.fetchone()

    if not member:
    
        return {
        "message":"You are not a member of this group 🤨"
    }
    
    #  MEMBERS RETRIVE PANA
    sql = """
        SELECT
        u.id,
        u.username,
        u.email
        FROM users u
        JOIN group_members gm
        ON u.id = gm.user_id
        WHERE gm.group_id = %s
    """
    
    values = (group_id,)
    
    cursor.execute(sql, values)
    

    members = cursor.fetchall()
    
    
    cursor.close()
    db.close()
    
    return members



# expense retrieve pana
@app.get("/groups/{group_id}/expenses")
def grpexp(
    group_id:int,current_user:dict = Depends
    (get_current_user)
    ):

    db =get_db()

    cursor = db.cursor(dictionary=True)


    # group exist ah nu check pana
    cursor.execute ("select * from groups_table WHERE id= %s"
                    ,(group_id,)
                    )
    existing_group = cursor.fetchone()
    if not existing_group:
        return{
            "message":"Group not found 😟"
        }

    # current member exist ah nu check pana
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
    member = cursor.fetchone()

    if not member:
        return {
        "message":"You are not a member of this group 🤨"
    }
    
    # expense retrive pana
    sql =" select * from expenses where group_id = %s"
    values =(group_id,)

    cursor.execute(sql, values)
    expenses = cursor.fetchall()   
    cursor.close()
    db.close()

    return expenses


# balance get pana splited exp check pana
@app.get("/groups/{group_id}/balance")
def balance(group_id:int,current_user:dict = Depends(get_current_user)
            ):
    db=get_db()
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
    
    # current member exist ah nu check pana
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
    member = cursor.fetchone()

    if not member:
        return {
        "message":"You are not a member of this group 🤨"
    }
    # balance calculate pana
    sql="""SELECT
    e.id AS expense_id,
    e.title,u.username,
    es.amount_owed,es.amount_paid,
    (es.amount_owed - es.amount_paid) AS balance
    FROM expense_splits es
    JOIN users u ON es.user_id=u.id
    JOIN expenses e ON es.expense_id=e.id
     WHERE e.group_id=%s"""
    
    values = (group_id,)
    cursor.execute(sql, values)
    balance = cursor.fetchall()

    cursor.close()
    db.close()

    return balance