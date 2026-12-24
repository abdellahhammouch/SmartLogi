from app.shared.models import PersonneMixin
from app.shared.schemas import PersonneUpdate


def apply_update(personne: PersonneMixin, data: PersonneUpdate) -> None:
    for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(personne, field, value)
