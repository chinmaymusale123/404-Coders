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
    data_status: Literal["archive_available", "sample_loaded"]
    comparison_note: str


class MeasurementSummary(BaseModel):
    mean: float
    median: float
    minimum: float
    maximum: float
    sample_count: int


class MeasurementPoint(BaseModel):
    hour_utc: str
    value: float
    sample_count: int


class GeophysicalMeasurement(BaseModel):
    measurement_id: str
    source_id: str
    planet: Literal["Earth", "Mars"]
    modality: Literal["magnetic", "electric"]
    measurement: str
    measurement_basis: Literal["direct_measurement", "derived_attribute"]
    source_parameters: list[str]
    derivation: str
    units: str
    data_product: str
    product_file: str
    product_url: str
    interval_start: str
    interval_end: str
    coordinate_frame: str | None
    aggregation: str
    quality_filter: str
    sample_count: int
    summary: MeasurementSummary
    hourly_averages: list[MeasurementPoint]
    checksum_algorithm: Literal["MD5", "SHA-256"]
    checksum_origin: Literal["PDS label", "computed locally"]
    source_checksum: str
    interpretation_note: str
