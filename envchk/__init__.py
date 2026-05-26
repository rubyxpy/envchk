"""envchk - Environment variable validation and checking utility.

This package provides tools for validating environment variables in your applications,
ensuring required variables are present and conform to expected types and constraints.
"""

from typing import Dict, List, Optional, Any, Callable, Union
import os
import re
from dataclasses import dataclass


__version__ = "0.1.0"
__all__ = [
    "EnvVar",
    "EnvChecker",
    "ValidationError",
    "check_env",
    "require_env",
    "get_env_int",
    "get_env_bool",
    "get_env_list",
]


class ValidationError(Exception):
    """Raised when environment variable validation fails."""
    pass


@dataclass
class EnvVar:
    """Represents an environment variable with validation rules."""
    name: str
    required: bool = True
    default: Optional[str] = None
    pattern: Optional[str] = None
    choices: Optional[List[str]] = None
    validator: Optional[Callable[[str], bool]] = None
    description: str = ""


class EnvChecker:
    """Environment variable checker with validation capabilities."""

    def __init__(self) -> None:
        self.variables: List[EnvVar] = []
        self.errors: List[str] = []

    def add(self, env_var: EnvVar) -> "EnvChecker":
        """Add an environment variable to check."""
        self.variables.append(env_var)
        return self

    def validate(self) -> bool:
        """Validate all registered environment variables."""
        self.errors = []
        for var in self.variables:
            value = os.environ.get(var.name)
            
            if value is None:
                if var.required and var.default is None:
                    self.errors.append(f"Required variable {var.name} is not set")
                continue
            
            if var.pattern and not re.match(var.pattern, value):
                self.errors.append(f"{var.name} does not match pattern {var.pattern}")
            
            if var.choices and value not in var.choices:
                self.errors.append(f"{var.name} must be one of {var.choices}")
            
            if var.validator and not var.validator(value):
                self.errors.append(f"{var.name} failed custom validation")
        
        return len(self.errors) == 0

    def get_errors(self) -> List[str]:
        """Get list of validation errors."""
        return self.errors


def check_env(name: str, default: Optional[str] = None) -> Optional[str]:
    """Get environment variable value or default."""
    return os.environ.get(name, default)


def require_env(name: str) -> str:
    """Get required environment variable or raise ValidationError."""
    value = os.environ.get(name)
    if value is None:
        raise ValidationError(f"Required environment variable {name} is not set")
    return value


def get_env_int(name: str, default: Optional[int] = None) -> Optional[int]:
    """Get environment variable as integer."""
    value = os.environ.get(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        raise ValidationError(f"{name} must be an integer, got: {value}")


def get_env_bool(name: str, default: bool = False) -> bool:
    """Get environment variable as boolean."""
    value = os.environ.get(name)
    if value is None:
        return default
    return value.lower() in ("true", "1", "yes", "on")


def get_env_list(name: str, separator: str = ",", default: Optional[List[str]] = None) -> List[str]:
    """Get environment variable as list of strings."""
    value = os.environ.get(name)
    if value is None:
        return default or []
    return [item.strip() for item in value.split(separator) if item.strip()]
