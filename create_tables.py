from database.connection import engine, Base
from database.models import Document, ChatHistory

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")