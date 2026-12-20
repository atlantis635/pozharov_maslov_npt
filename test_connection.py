from sqlalchemy import text

from incident_system.db.connection import engine

with engine.connect() as connection:
    result = connection.execute(text("SELECT current_database()"))
    print(result.scalar_one())