

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-0c835b58a9434b7b8d93c6d6d35a228d-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE1MjEwMDQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjYWVkLTJjMDEtNzk5OS1hNWY3LTQ4NGRjN2JiYWM1YSJdfSwicnciOnsibnMiOlsiMDE5ZWNhZWQtMmMwMS03OTk5LWE1ZjctNDg0ZGM3YmJhYzVhIl19fSwicmlkIjoiNWQ5ZmI3NzMtNDVjMy00NjllLWFlZDItY2FjYjE0M2UxZTg2In0.M5cDQdzX1DrhHv2YKWDmtDvBwLzrLzO76FmJkWjIugH4JN9E9sD3JsaMfK1E70X7gs_3B_E3nwiLwhTTeXssBg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

