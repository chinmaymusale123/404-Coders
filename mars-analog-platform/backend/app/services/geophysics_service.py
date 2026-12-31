from app.schemas.geophysics import GeophysicalSource


GEOPHYSICAL_SOURCES = [
    GeophysicalSource(
        source_id="earth_mms_fields",
        planet="Earth",
        modality="magnetic",
        dataset="NASA Magnetospheric Multiscale (MMS) FIELDS",
        instrument="Fluxgate Magnetometer (FGM)",
        data_product="Level 2 magnetic field vectors",
        measured_parameters=["Bx", "By", "Bz", "field magnitude"],
        units=["nT"],
        archive_url="https://cdaweb.gsfc.nasa.gov/pub/data/mms/",
        data_status="archive_available",
        comparison_note=(
            "In-situ magnetospheric measurements; compare only with Mars observations "
            "selected from a compatible space-plasma region and coordinate frame."
        ),
    ),
    GeophysicalSource(
        source_id="earth_mms_edp",
        planet="Earth",
        modality="electric",
        dataset="NASA Magnetospheric Multiscale (MMS) FIELDS",
        instrument="Electric Fields and Waves (EDP)",
        data_product="Level 2 electric-field measurements",
        measured_parameters=["Ex", "Ey", "Ez"],
        units=["mV/m"],
        archive_url="https://cdaweb.gsfc.nasa.gov/pub/data/mms/",
        data_status="archive_available",
        comparison_note=(
            "Measures electric fields in Earth's magnetosphere, not surface "
            "electrostatic potential; match product, frame, region, and time coverage."
        ),
    ),
    GeophysicalSource(
        source_id="mars_maven_mag",
        planet="Mars",
        modality="magnetic",
        dataset="NASA Mars Atmosphere and Volatile EvolutioN (MAVEN)",
        instrument="Magnetometer (MAG)",
        data_product="Level 2 1-second magnetic field vectors",
        measured_parameters=["Bx", "By", "Bz", "field magnitude"],
        units=["nT"],
        archive_url="https://lasp.colorado.edu/maven/sdc/public/data/sci/mag/l2/",
        data_status="archive_available",
        comparison_note=(
            "Orbital in-situ measurements; these are not surface magnetic "
            "susceptibility values. Interpret with altitude, region, and coordinate frame."
        ),
    ),
    GeophysicalSource(
        source_id="mars_maven_lpw",
        planet="Mars",
        modality="electric",
        dataset="NASA Mars Atmosphere and Volatile EvolutioN (MAVEN)",
        instrument="Langmuir Probe and Waves (LPW)",
        data_product="Level 2 electric-field wave spectra (WE12)",
        measured_parameters=[
            "low-frequency electric-field wave power (0.05-10 Hz)",
            "electric spectra (up to 2 MHz)",
        ],
        units=["(V/m)^2/Hz"],
        archive_url="https://lasp.colorado.edu/maven/sdc/public/data/sci/lpw/l2/",
        data_status="archive_available",
        comparison_note=(
            "Wave spectral density is not a static electrostatic potential. It must "
            "not be compared numerically with MMS electric-field components."
        ),
    ),
]


def list_geophysical_sources() -> list[GeophysicalSource]:
    """Return source metadata; archive availability does not imply local ingestion."""
    return list(GEOPHYSICAL_SOURCES)
