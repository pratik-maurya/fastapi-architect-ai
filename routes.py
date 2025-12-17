from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlmodel import Session, select
from typing import List
from textblob import TextBlob

# Internal imports
from database import engine
from models import ArchitectData, User, Token
from security import verify_password, create_access_token, decode_access_token

router = APIRouter()

# ---------------------------------------------------------
# 1. CORE DEPENDENCY (Must be at the top!)
# ---------------------------------------------------------
def get_session():
    """Opens a fresh database session for each request."""
    with Session(engine) as session:
        yield session

# ---------------------------------------------------------
# 2. SECURITY GUARD (Depends on get_session)
# ---------------------------------------------------------
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_user(token: str = Depends(oauth2_scheme), session: Session = Depends(get_session)):
    """Validates the token and returns the user."""
    username = decode_access_token(token)
    if not username:
         raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = session.get(User, username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# ---------------------------------------------------------
# 3. PUBLIC ROUTES (No Lock)
# ---------------------------------------------------------

@router.get("/")
def read_root():
    return {"message": "Welcome to the Secure Architect Agency!"}

@router.post("/token", response_model=Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    user = session.get(User, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/list", response_model=List[ArchitectData])
def list_architects(session: Session = Depends(get_session)):
    statement = select(ArchitectData)
    results = session.exec(statement).all()
    return results

@router.get("/architect/{id}")
def get_architect(id: int, session: Session = Depends(get_session)):
    architect = session.get(ArchitectData, id)
    if not architect:
        raise HTTPException(status_code=404, detail="Architect not found")
    return architect

# ---------------------------------------------------------
# 4. PROTECTED ROUTES (Locked 🔒)
# ---------------------------------------------------------

@router.post("/hire")
def hire_architect(
    data: ArchitectData, 
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    # --- AI ANALYSIS START ---
    # 1. Feed the bio into the AI
    blob = TextBlob(data.bio)
    
    # 2. Get the sentiment polarity (-1.0 to +1.0)
    score = blob.sentiment.polarity
    data.sentiment_score = score
    
    # Optional: Reject "Toxic" profiles automatically?
    # if score < -0.5:
    #     raise HTTPException(status_code=400, detail="Bio is too negative!")
    # --- AI ANALYSIS END ---

    session.add(data)
    session.commit()
    session.refresh(data)
    return data

@router.delete("/architect/{id}")
def fire_architect(
    id: int, 
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user) # <--- The Lock
):
    architect = session.get(ArchitectData, id)
    if not architect:
        raise HTTPException(status_code=404, detail="Architect not found")
    session.delete(architect)
    session.commit()
    return {"message": "Architect fired successfully"}