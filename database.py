from sqlmodel import SQLModel, create_engine

# This tells the code to save data in a file named "architects.db"
sqlite_file_name = "architects.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# The engine is the "motor" that drives the connection
engine = create_engine(sqlite_url)

# This function creates the tables if they don't exist yet
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)