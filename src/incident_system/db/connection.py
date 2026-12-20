import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv(".env")

engine = create_engine(os.environ["DATABASE_URL"])
