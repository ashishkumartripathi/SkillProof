import json
from pathlib import Path

from backend.app.db.database import SessionLocal
from backend.app.models.opportunity import Opportunity
from backend.app.schemas.opportunity import OpportunityBase
from backend.app.services.opportunity_service import create_opportunity


SEED_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "seed"
    / "opportunities.json"
)


def seed_opportunities():
    with open(SEED_FILE, "r", encoding="utf-8") as file:
        opportunities = json.load(file)

    db = SessionLocal()

    try:
        created_count = 0
        skipped_count = 0

        for opportunity_data in opportunities:
            existing = (
                db.query(Opportunity)
                .filter(Opportunity.title == opportunity_data["title"])
                .first()
            )

            if existing:
                skipped_count += 1
                continue

            validated_data = OpportunityBase.model_validate(opportunity_data)
            create_opportunity(db, validated_data)
            created_count += 1

        print(f"Created: {created_count}")
        print(f"Skipped existing: {skipped_count}")

    finally:
        db.close()


if __name__ == "__main__":
    seed_opportunities()