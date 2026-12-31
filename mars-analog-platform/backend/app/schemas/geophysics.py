from typing import Literal

from pydantic import BaseModel


class GeophysicalSource(BaseModel):
    source_id: str
    planet: Literal["Earth", "Mars"]
    modality: Literal["magnetic", "electric"]
    dataset: str
    instrument: str
    data_product: str
    measured_parameters: list[str]
    units: list[str]
    archive_url: str
    data_status: Literal["archive_available"]
    comparison_note: str
