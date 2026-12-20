from incident_system.db.connection import engine
from incident_system.db.models import Base


Base.metadata.create_all(engine)

print("Таблицы созданы")