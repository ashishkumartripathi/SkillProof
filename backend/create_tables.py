from backend.app.db.database import Base, engine
import backend.app.models


print("Creating SkillProof database tables...")

Base.metadata.create_all(bind=engine)

print("Database tables created successfully.")