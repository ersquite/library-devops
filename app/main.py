from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy import select, or_, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import Book, Reader, Loan
from .schemas import BookCreate, BookOut, ReaderCreate, ReaderOut, LoanCreate, LoanOut


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Library Management System",
    description="Кітаптарды, оқырмандарды және кітап беру/қайтаруды басқару жүйесі",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["General"])
def home():
    return {"message": "Library Management System is running", "docs": "/docs"}


@app.get("/health", tags=["Monitoring"])
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable")


@app.post("/books", response_model=BookOut, status_code=201, tags=["Books"])
def add_book(data: BookCreate, db: Session = Depends(get_db)):
    book = Book(
        title=data.title.strip(),
        author=data.author.strip(),
        year=data.year,
        available=data.copies,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@app.get("/books", response_model=list[BookOut], tags=["Books"])
def list_books(
    search: str | None = Query(default=None, max_length=200),
    db: Session = Depends(get_db),
):
    query = select(Book).order_by(Book.id)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(or_(Book.title.ilike(pattern), Book.author.ilike(pattern)))
    return db.scalars(query).all()


@app.get("/books/{book_id}", response_model=BookOut, tags=["Books"])
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.post("/readers", response_model=ReaderOut, status_code=201, tags=["Readers"])
def add_reader(data: ReaderCreate, db: Session = Depends(get_db)):
    reader = Reader(name=data.name.strip(), email=str(data.email).lower())
    db.add(reader)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Reader email already exists")
    db.refresh(reader)
    return reader


@app.get("/readers", response_model=list[ReaderOut], tags=["Readers"])
def list_readers(db: Session = Depends(get_db)):
    return db.scalars(select(Reader).order_by(Reader.id)).all()


@app.post("/loans", response_model=LoanOut, status_code=201, tags=["Loans"])
def borrow_book(data: LoanCreate, db: Session = Depends(get_db)):
    book = db.get(Book, data.book_id)
    reader = db.get(Reader, data.reader_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    if reader is None:
        raise HTTPException(status_code=404, detail="Reader not found")
    if book.available < 1:
        raise HTTPException(status_code=409, detail="Book is not available")

    book.available -= 1
    loan = Loan(book_id=book.id, reader_id=reader.id)
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan


@app.post("/loans/{loan_id}/return", tags=["Loans"])
def return_book(loan_id: int, db: Session = Depends(get_db)):
    loan = db.get(Loan, loan_id)
    if loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")
    if loan.returned_at is not None:
        raise HTTPException(status_code=409, detail="Book already returned")

    book = db.get(Book, loan.book_id)
    loan.returned_at = __import__("datetime").datetime.utcnow()
    book.available += 1
    db.commit()
    return {"message": "Book returned successfully", "loan_id": loan_id}


@app.get("/loans", response_model=list[LoanOut], tags=["Loans"])
def list_loans(active_only: bool = False, db: Session = Depends(get_db)):
    query = select(Loan).order_by(Loan.id)
    if active_only:
        query = query.where(Loan.returned_at.is_(None))
    return db.scalars(query).all()
