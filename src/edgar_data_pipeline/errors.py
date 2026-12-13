"""Custom exceptions for the edgar-data-pipeline."""


class EdgarPipelineError(Exception):
    """Base for all pipeline errors."""


class CikNotFoundError(EdgarPipelineError):
    """Raised when EDGAR has no companyfacts for the given CIK."""

    def __init__(self, cik: str) -> None:
        self.cik = cik
        super().__init__(f"CIK {cik!r} not found — check `cik` in config.")


class TaxonomyNotFoundError(EdgarPipelineError):
    """Raised when the taxonomy key is absent from companyfacts."""

    def __init__(self, taxonomy: str) -> None:
        self.taxonomy = taxonomy
        super().__init__(f"Taxonomy {taxonomy!r} not found in companyfacts.")


class TagNotFoundError(EdgarPipelineError):
    """Raised when the XBRL tag is absent from the given taxonomy."""

    def __init__(self, xbrl_tag: str, taxonomy: str) -> None:
        self.xbrl_tag = xbrl_tag
        self.taxonomy = taxonomy
        super().__init__(f"Tag {xbrl_tag!r} not found in taxonomy {taxonomy!r}.")


class UnitNotFoundError(EdgarPipelineError):
    """Raised when the tag has no facts in the requested unit."""

    def __init__(self, unit: str, available: list[str]) -> None:
        self.unit = unit
        self.available = available
        super().__init__(
            f"Unit {unit!r} not found; available: {available}"
        )
