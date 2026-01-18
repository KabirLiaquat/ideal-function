class AssignmentError(Exception):
    """Base exception for the assignment project."""

class DataValidationError(AssignmentError):
    """Raised when CSV data is missing required columns or has invalid format."""

class MappingError(AssignmentError):
    """Raised when mapping cannot be performed due to missing chosen ideal functions."""
