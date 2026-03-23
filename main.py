from fastapi import FastAPI
from dotenv import load_dotenv
from routers import suggest

load_dotenv()

app = FastAPI(title="AI Bundle Suggester")
app.include_router(suggest.router)
