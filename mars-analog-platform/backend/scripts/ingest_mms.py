"""Run with the original MMS CDF as argument after MAVEN ingestion."""
import hashlib
import json
import sys
from pathlib import Path
import cdflib
import numpy as np

NAME = "mms1_fgm_srvy_l2_20150901_v4.18.0.cdf"
URL = "https://lasp.colorado.edu/mms/sdc/public/files/api/v1/download/science?file=" + NAME


def extract(path):
    f = cdflib.CDF(path)
    key = "mms1_fgm_b_gse_srvy_l2"
    a = f.varattsget(key)
    if a["UNITS"] != "nT" or path.name != NAME:
        raise ValueError("Expected the pinned MMS-1 FGM nT product")
    b = f.varget(key)
    epoch = f.varget("Epoch")
    valid = (f.varget("mms1_fgm_flag_srvy_l2") == 0)
    valid &= ((b >= a["VALIDMIN"]) & (b <= a["VALIDMAX"]) & np.isfinite(b)).all(axis=1)
    times, ix = np.unique(epoch[valid], return_index=True)
    t = cdflib.cdfepoch.to_datetime(times)
    day = t.astype("datetime64[D]") == np.datetime64("2015-09-01")
    t, b = t[day], b[valid][ix][day]
    v = np.linalg.norm(b[:, :3].astype(float), axis=1)
    if not len(v) or not np.allclose(v, b[:, 3], atol=0.001):
        raise ValueError("Missing records or inconsistent Btotal")
    hours = t.astype("datetime64[h]").astype(int) % 24
    points = [dict(hour_utc=f"{h:02d}:00", value=round(float(v[hours == h].mean()), 6),
                   sample_count=int((hours == h).sum())) for h in np.unique(hours)]
    return dict(
        measurement_id="mms1-fgm-magnitude-2015-09-01", source_id="earth_mms_fields",
        planet="Earth", modality="magnetic", measurement="Magnetic-field magnitude",
        measurement_basis="derived_attribute", source_parameters=["Bx", "By", "Bz"],
        derivation="Vector magnitude sqrt(Bx² + By² + Bz²), checked against Btotal.",
        units="nT", data_product="MMS-1 FGM survey Level 2", product_file=NAME,
        product_url=URL, interval_start=str(t[0])+"Z", interval_end=str(t[-1])+"Z",
        coordinate_frame="GSE", aggregation="Hourly UTC sample means at native cadence.",
        quality_filter="Flag 0, finite in-range records, unique UTC times on 2015-09-01.",
        sample_count=len(v), hourly_averages=points,
        summary=dict(mean=float(v.mean()), median=float(np.median(v)), minimum=float(v.min()),
                     maximum=float(v.max()), sample_count=len(v)),
        checksum_algorithm="SHA-256", checksum_origin="computed locally",
        source_checksum=hashlib.sha256(path.read_bytes()).hexdigest(),
        interpretation_note="Local field at MMS-1, not a surface measurement.")


if __name__ == "__main__":
    earth = extract(Path(sys.argv[1]))
    root = Path(__file__).resolve().parents[2]
    target = root / "backend/app/data/geophysics_measurements.json"
    rows = [r for r in json.loads(target.read_text()) if r["source_id"] != earth["source_id"]]
    for file in (target, root / "frontend/api/data" / target.name, root.parent / "api/data" / target.name):
        file.write_text(json.dumps(rows + [earth], indent=2) + "\n")
