"""Fill an empty development database with sample data: python -m app.seed

Never run this against the live app: the sample password is public.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Collection, Poem, Reaction, User
from app.security import hash_password

SAMPLE_PASSWORD = "poetry-sample-1"


def seed(db: Session) -> bool:
    """Add the sample data. Return False, changing nothing, if there are users."""
    if db.scalar(select(User.id).limit(1)) is not None:
        return False

    amal, badr, celine = (
        User(
            username=name,
            email=f"{name}@example.com",
            password_hash=hash_password(SAMPLE_PASSWORD),
        )
        for name in ("amal", "badr", "celine")
    )

    tide = Poem(
        author=amal,
        title="Low Tide",
        body="The sea steps back to read\nwhat it has written on the sand,\n"
        "frowns at a line or two,\nand comes to cross them out.",
    )
    kettle = Poem(
        author=amal,
        title="Kettle",
        body="All morning it says nothing.\nThen, asked for one small thing,\n"
        "it tells me everything at once.",
    )
    stairs = Poem(
        author=badr,
        title="The Ninth Stair",
        body="Eight stairs keep quiet in the night.\nThe ninth one knows my name\n"
        "and says it to the sleeping house\nwhenever I come late.",
    )
    map_fold = Poem(
        author=badr,
        title="Folded Map",
        body="I never fold it back the way it was.\nEach journey leaves a crease,\n"
        "a road across the roads,\nleading to places no one drew.",
    )
    seeds = Poem(
        author=celine,
        title="Seed Packet",
        body="On the front, a garden in July.\nInside, the sound of almost nothing,\n"
        "shaken by a hand\nthat wants to be believed.",
    )

    amal.following = [badr, celine]
    badr.following = [amal]

    db.add_all(
        [
            amal,
            badr,
            celine,
            Reaction(user=amal, poem=stairs, is_like=True),
            Reaction(user=badr, poem=tide, is_like=True),
            Reaction(user=celine, poem=tide, is_like=True),
            Reaction(user=celine, poem=map_fold, is_like=False),
            Collection(
                owner=amal,
                name="Around the house",
                description="Small things that make noise.",
                poems=[kettle, stairs],
            ),
            Collection(owner=celine, name="Outdoors", poems=[tide, map_fold, seeds]),
        ]
    )
    db.commit()
    return True


def main() -> None:
    with SessionLocal() as db:
        if seed(db):
            print(f"Added the sample data. Every user's password is {SAMPLE_PASSWORD}")
        else:
            print("Nothing added: the database already has users.")


if __name__ == "__main__":
    main()
