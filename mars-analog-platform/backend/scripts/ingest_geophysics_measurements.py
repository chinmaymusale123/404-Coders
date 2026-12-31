import argparse
import hashlib
import json
import math
import statistics
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from cdflib import CDF


PDS_NAMESPACE = {"p": "http://pds.nasa.gov/pds4/pds/v1"}
MAG_ARCHIVE = "https://lasp.colorado.edu/maven/sdc/public/data/sci/mag/l2/2015/09"
LPW_ARCHIVE = "https://lasp.colorado.edu/maven/sdc/public/data/sci/lpw/l2/2015/09"
OUTPUT_PATH = (
    Path(__file__).resolve().parents[1]
    / "app"
    / "data"
    / "geophysics_measurements.json"
)


def _iso_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace(
        "+00:00", "Z"
    )


def _summary(values: list[float]) -> dict[str, float | int]:
    if not values:
        raise ValueError("No valid measurements were found for the requested interval.")
    return {
        "mean": round(statistics.fmean(values), 6),
        "median": round(statistics.median(values), 6),
        "minimum": round(min(values), 6),
        "maximum": round(max(values), 6),
        "sample_count": len(values),
    }


def _hourly_means(
    values_by_hour: dict[int, list[float]],
) -> list[dict[str, float | int | str]]:
    return [
        {
            "hour_utc": f"{hour:02d}:00",
            "value": round(statistics.fmean(values), 6),
            "sample_count": len(values),
        }
        for hour, values in sorted(values_by_hour.items())
        if values
    ]


def _pds_field_map(record: ET.Element) -> dict[str, tuple[int, int]]:
    fields = {}
    for field in record.findall("p:Field_Character", PDS_NAMESPACE):
        name = field.findtext("p:name", namespaces=PDS_NAMESPACE)
        location = field.findtext("p:field_location", namespaces=PDS_NAMESPACE)
        length = field.findtext("p:field_length", namespaces=PDS_NAMESPACE)
        if name and location and length:
            fields[name] = (int(location) - 1, int(length))
    return fields


def _pds_field(row: bytes, fields: dict[str, tuple[int, int]], name: str) -> str:
    start, width = fields[name]
    return row[start : start + width].decode("ascii").strip()


def _parse_sample_time(value: str) -> datetime:
    year, day_of_year, hour, minute, second, millisecond = map(int, value.split())
    return datetime(year, 1, 1, tzinfo=timezone.utc) + timedelta(
        days=day_of_year - 1,
        hours=hour,
        minutes=minute,
        seconds=second,
        milliseconds=millisecond,
    )


def _read_magnetic_measurement(data_path: Path, label_path: Path) -> dict:
    root = ET.parse(label_path).getroot()
    file_name = root.findtext(
        ".//p:File_Area_Observational/p:File/p:file_name",
        namespaces=PDS_NAMESPACE,
    )
    product_title = root.findtext(".//p:title", namespaces=PDS_NAMESPACE) or ""
    file_comment = root.findtext(
        ".//p:File_Area_Observational/p:File/p:comment",
        namespaces=PDS_NAMESPACE,
    ) or ""
    checksum = root.findtext(
        ".//p:File_Area_Observational/p:File/p:md5_checksum",
        namespaces=PDS_NAMESPACE,
    )
    if file_name != data_path.name or not checksum:
        raise ValueError("MAG data file does not match the PDS label.")
    if "planetocentric" not in product_title.lower() or "nT" not in file_comment:
        raise ValueError("MAG PDS label does not validate planetocentric nT measurements.")

    actual_checksum = hashlib.md5(data_path.read_bytes()).hexdigest()
    if actual_checksum.lower() != checksum.lower():
        raise ValueError("MAG data file MD5 does not match the PDS label.")

    start_text = root.findtext(".//p:start_date_time", namespaces=PDS_NAMESPACE)
    if not start_text:
        raise ValueError("MAG PDS label is missing its observation start time.")
    observation_date = datetime.fromisoformat(start_text.replace("Z", "+00:00")).date()

    table = root.find(".//p:Table_Character", PDS_NAMESPACE)
    record = table.find("p:Record_Character", PDS_NAMESPACE) if table is not None else None
    if table is None or record is None:
        raise ValueError("MAG PDS label is missing its fixed-width data table.")

    offset = int(table.findtext("p:offset", namespaces=PDS_NAMESPACE))
    fields = _pds_field_map(record)
    required_fields = {
        "SAMPLE UTC",
        "BX PLANETOCENTRIC",
        "BY PLANETOCENTRIC",
        "BZ PLANETOCENTRIC",
    }
    if not required_fields.issubset(fields):
        raise ValueError("MAG PDS label does not contain the expected planetocentric fields.")

    component_values: dict[str, list[float]] = {
        "bx": [],
        "by": [],
        "bz": [],
        "magnitude": [],
    }
    hourly: dict[int, list[float]] = defaultdict(list)
    first_time = None
    last_time = None
    invalid_rows = 0

    with data_path.open("rb") as source:
        source.seek(offset)
        for row in source:
            row = row.rstrip(b"\r\n")
            if not row:
                continue
            try:
                sample_time = _parse_sample_time(_pds_field(row, fields, "SAMPLE UTC"))
                if sample_time.date() != observation_date:
                    continue
                bx, by, bz = (
                    float(_pds_field(row, fields, name))
                    for name in (
                        "BX PLANETOCENTRIC",
                        "BY PLANETOCENTRIC",
                        "BZ PLANETOCENTRIC",
                    )
                )
                magnitude = math.hypot(bx, by, bz)
                if not all(math.isfinite(value) for value in (bx, by, bz, magnitude)):
                    raise ValueError("Non-finite MAG value.")
            except (ValueError, KeyError, IndexError):
                invalid_rows += 1
                continue

            first_time = sample_time if first_time is None else first_time
            last_time = sample_time
            for name, value in (
                ("bx", bx),
                ("by", by),
                ("bz", bz),
                ("magnitude", magnitude),
            ):
                component_values[name].append(value)
            hourly[sample_time.hour].append(magnitude)

    if not component_values["magnitude"]:
        raise ValueError("MAG file contained no valid records for its labeled UTC date.")

    return {
        "measurement_id": "maven-mag-magnitude-2015-09-01",
        "source_id": "mars_maven_mag",
        "planet": "Mars",
        "modality": "magnetic",
        "measurement": "Magnetic-field magnitude",
        "measurement_basis": "derived_attribute",
        "source_parameters": ["Bx", "By", "Bz"],
        "derivation": (
            "Per-record Euclidean magnitude sqrt(Bx^2 + By^2 + Bz^2) from the "
            "calibrated planetocentric components; hourly values are means of "
            "those per-record magnitudes."
        ),
        "units": "nT",
        "data_product": "MAVEN MAG Level 2 planetocentric 1-second vectors",
        "product_file": data_path.name,
        "product_url": f"{MAG_ARCHIVE}/{data_path.name}",
        "interval_start": _iso_utc(first_time),
        "interval_end": _iso_utc(last_time),
        "coordinate_frame": "Planetocentric",
        "aggregation": "Hourly UTC means; summary statistics use all valid 1-second records.",
        "quality_filter": (
            "Finite calibrated vectors on the date in the PDS label; "
            f"{invalid_rows} invalid rows excluded."
        ),
        "sample_count": len(component_values["magnitude"]),
        "summary": _summary(component_values["magnitude"]),
        "hourly_averages": _hourly_means(hourly),
        "checksum_algorithm": "MD5",
        "checksum_origin": "PDS label",
        "source_checksum": checksum.lower(),
        "interpretation_note": (
            "This is an orbital magnetic-field observation, not surface "
            "susceptibility or a measurement at an Earth analog site."
        ),
    }


def _read_spacecraft_potential(data_path: Path) -> dict:
    cdf = CDF(str(data_path))
    attributes = cdf.varattsget("data")
    description = str(attributes.get("CATDESC", ""))
    units = str(attributes.get("UNITS", ""))
    flag_description = str(cdf.varattsget("flag").get("CATDESC", ""))
    if "spacecraft potential" not in description.lower() or "[v]" not in units.lower():
        raise ValueError("LPW CDF does not describe spacecraft potential in volts.")
    if "above 50" not in flag_description.lower():
        raise ValueError("LPW CDF does not document the expected quality-flag threshold.")

    values = cdf.varget("data").reshape(-1)
    flags = cdf.varget("flag").reshape(-1)
    times = cdf.varget("time_unix").reshape(-1)
    if not (len(values) == len(flags) == len(times)):
        raise ValueError("LPW potential, flag, and time arrays have different lengths.")

    hourly: dict[int, list[float]] = defaultdict(list)
    accepted_values = []
    accepted_times = []
    for value, flag, timestamp in zip(values, flags, times):
        value = float(value)
        flag = float(flag)
        timestamp = float(timestamp)
        if not all(math.isfinite(item) for item in (value, flag, timestamp)) or flag <= 50:
            continue
        sample_time = datetime.fromtimestamp(timestamp, timezone.utc)
        if sample_time.date() != date(2015, 9, 1):
            continue
        accepted_values.append(value)
        accepted_times.append(sample_time)
        hourly[sample_time.hour].append(value)

    if not accepted_values:
        raise ValueError("LPW file contained no quality-screened values for 2015-09-01.")

    return {
        "measurement_id": "maven-lpw-spacecraft-potential-2015-09-01",
        "source_id": "mars_maven_sc_potential",
        "planet": "Mars",
        "modality": "electric",
        "measurement": "Spacecraft potential",
        "measurement_basis": "direct_measurement",
        "source_parameters": ["LPW data variable: Spacecraft potential [V]"],
        "derivation": (
            "Individual values are the calibrated LPW spacecraft-potential product; "
            "hourly means and summary statistics are derived aggregates."
        ),
        "units": "V",
        "data_product": "MAVEN LPW Level 2 merged spacecraft potential (mrgscpot)",
        "product_file": data_path.name,
        "product_url": f"{LPW_ARCHIVE}/{data_path.name}",
        "interval_start": _iso_utc(accepted_times[0]),
        "interval_end": _iso_utc(accepted_times[-1]),
        "coordinate_frame": None,
        "aggregation": "Hourly UTC means; summary statistics use quality-screened records.",
        "quality_filter": (
            "Finite data, time, and flag values; retained only product quality flags "
            "greater than 50, as specified by the CDF metadata."
        ),
        "sample_count": len(accepted_values),
        "summary": _summary(accepted_values),
        "hourly_averages": _hourly_means(hourly),
        "checksum_algorithm": "SHA-256",
        "checksum_origin": "computed locally",
        "source_checksum": hashlib.sha256(data_path.read_bytes()).hexdigest(),
        "interpretation_note": (
            "Spacecraft potential describes the LPW instrument environment. It is "
            "not Mars surface potential or a static surface electric field."
        ),
    }


def build_measurements(
    mag_path: Path, label_path: Path, potential_path: Path
) -> list[dict]:
    return [
        _read_magnetic_measurement(mag_path, label_path),
        _read_spacecraft_potential(potential_path),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build compact summaries from public MAVEN MAG and LPW products."
    )
    parser.add_argument("--mag-file", required=True, type=Path)
    parser.add_argument("--mag-label", required=True, type=Path)
    parser.add_argument("--potential-file", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    arguments = parser.parse_args()

    measurements = build_measurements(
        arguments.mag_file,
        arguments.mag_label,
        arguments.potential_file,
    )
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(
        json.dumps(measurements, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(measurements)} validated measurement summaries to {arguments.output}")


if __name__ == "__main__":
    main()
