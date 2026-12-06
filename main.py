import urllib
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String  , func
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# 1. SQL Server Express Connection Setup
params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=expence_tracker;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

DATABASE_URL = f"mssql+pyodbc:///?odbc_connect={params}"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Database Table Model
class ExpenseDB(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    item = Column(String(100))
    amount = Column(Integer)
    category = Column(String(50))

Base.metadata.create_all(bind=engine)

# 3. Pydantic Validation Model
class ExpenseCreate(BaseModel):
    item: str
    amount: int
    category: str

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"message": "Connected to SQL Server Express!"}

@app.post("/add-expense", status_code=201)
def add_expense(expense: ExpenseCreate, db: Session = Depends(get_db)):
    new_expense = ExpenseDB(item=expense.item, amount=expense.amount, category=expense.category)
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return {"status": "Saved in SQL Server!", "data": new_expense}

@app.get("/expenses/{category_name}")
def get_by_category(category_name : str , db : Session = Depends(get_db)):
    items = db.query(ExpenseDB).filter(ExpenseDB.category == category_name).all()
    total = sum(e.amount for e in items)
    return {"category" : category_name , "total" : total , "items" : items}

# Category-wise Summary (SQL GROUP BY) + Monthly Budget Alert API
@app.get("/summary")
def get_summary(budget: int = 5000, db: Session = Depends(get_db)):
    # 1. SQL mein: SELECT category, SUM(amount) FROM expenses GROUP BY category
    results = (
        db.query(ExpenseDB.category, func.sum(ExpenseDB.amount).label("total"))
        .group_by(ExpenseDB.category)
        .all()
    )

    # 2. Results ko clean dictionary list mein badalna
    breakdown = [{"category": row.category, "total": row.total} for row in results]
    total_spent = sum(row.total for row in results)

    # 3. Budget Alert Logic
    status = "Warning! Budget Exceeded!" if total_spent > budget else "Safe! Within Budget"

    return {
        "monthly_budget": budget,
        "total_spent": total_spent,
        "remaining": budget - total_spent,
        "alert_status": status,
        "category_breakdown": breakdown
    }



@app.put("/update-expense/{expense_id}")
def update_expense(expense_id: int, updated: ExpenseCreate, db: Session = Depends(get_db)):
    item = db.query(ExpenseDB).filter(ExpenseDB.id == expense_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Expense ID not found")
    item.item = updated.item
    item.amount = updated.amount
    item.category = updated.category
    db.commit()
    return {"status": "Updated!", "data": item}

@app.delete("/delete-expense/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    item = db.query(ExpenseDB).filter(ExpenseDB.id == expense_id).first()
    if not item:
        # raise "Your item not found please give me correct item . "
        raise HTTPException(status_code=404, detail="Expense ID not found")
    db.delete(item)
    db.commit()
    return {"status": "Deleted!"}
