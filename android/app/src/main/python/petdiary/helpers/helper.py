from ..models.pet import Pet
from ..models.event import Event


def asdict_pet(p: Pet) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "birthday": p.birthday,
        "species": p.species,
        "breed": p.breed,
        "notes": p.notes,
    }


def asdict_event(e: Event) -> dict:
    return {
        "id": e.id,
        "pet_id": e.pet_id,
        "event_type": e.event_type,
        "occurred_at": e.occurred_at,
        "notes": e.notes,
    }
