from typing import Optional
from sqlmodel import Field, SQLModel

# 1. The Architect Table (Now with Bio and Sentiment!)
class ArchitectData(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    role: str
    experience: int
    bio: str              # New field
    sentiment_score: float = 0.0 # New field

# 2. The User Table (For Login)
class User(SQLModel, table=True):
    username: str = Field(primary_key=True)
    hashed_password: str

# 3. The Token Model (Not a table, just a response shape)
class Token(SQLModel):
    access_token: str
    token_type: str