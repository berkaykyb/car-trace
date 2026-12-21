"""Errors that can be reported by the command line without a traceback."""


class CarTraceError(ValueError):
    """Invalid inputs, artifacts, or experiment state."""
