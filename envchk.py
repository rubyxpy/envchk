"""Environment variable checker with comprehensive validation logic."""

import os
import re
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass


@dataclass
class ValidationRule:
    """Represents a validation rule for an environment variable."""
    name: str
    required: bool = True
    pattern: Optional[str] = None
    validator: Optional[Callable[[str], bool]] = None
    default: Optional[str] = None
    description: str = ""


class EnvCheckError(Exception):
    """Base exception for environment validation errors."""
    pass


class MissingEnvVarError(EnvCheckError):
    """Raised when a required environment variable is missing."""
    pass


class InvalidEnvVarError(EnvCheckError):
    """Raised when an environment variable fails validation."""
    pass


class EnvChecker:
    """Validates environment variables against defined rules."""

    def __init__(self):
        self.rules: Dict[str, ValidationRule] = {}
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def add_rule(self, rule: ValidationRule) -> None:
        """Add a validation rule for an environment variable."""
        self.rules[rule.name] = rule

    def check(self, var_name: str, required: bool = True, pattern: Optional[str] = None,
              validator: Optional[Callable[[str], bool]] = None, default: Optional[str] = None,
              description: str = "") -> Optional[str]:
        """Check a single environment variable and return its value."""
        rule = ValidationRule(
            name=var_name,
            required=required,
            pattern=pattern,
            validator=validator,
            default=default,
            description=description
        )
        self.add_rule(rule)
        return self._validate_rule(rule)

    def _validate_rule(self, rule: ValidationRule) -> Optional[str]:
        """Validate a single rule against the environment."""
        value = os.environ.get(rule.name)

        # Handle missing variable
        if value is None:
            if rule.required:
                error_msg = f"Required environment variable '{rule.name}' is not set"
                if rule.description:
                    error_msg += f": {rule.description}"
                self.errors.append(error_msg)
                raise MissingEnvVarError(error_msg)
            elif rule.default is not None:
                self.warnings.append(
                    f"Optional variable '{rule.name}' not set, using default: {rule.default}"
                )
                return rule.default
            return None

        # Validate pattern if provided
        if rule.pattern and not re.match(rule.pattern, value):
            error_msg = f"Environment variable '{rule.name}' does not match pattern '{rule.pattern}': {value}"
            self.errors.append(error_msg)
            raise InvalidEnvVarError(error_msg)

        # Validate with custom validator if provided
        if rule.validator and not rule.validator(value):
            error_msg = f"Environment variable '{rule.name}' failed custom validation: {value}"
            self.errors.append(error_msg)
            raise InvalidEnvVarError(error_msg)

        return value

    def validate_all(self, raise_on_error: bool = True) -> Dict[str, Optional[str]]:
        """Validate all registered rules and return a dictionary of values."""
        results: Dict[str, Optional[str]] = {}
        self.errors.clear()
        self.warnings.clear()

        for rule in self.rules.values():
            try:
                results[rule.name] = self._validate_rule(rule)
            except EnvCheckError:
                if raise_on_error:
                    raise
                results[rule.name] = None

        return results

    def get_errors(self) -> List[str]:
        """Return list of validation errors."""
        return self.errors.copy()

    def get_warnings(self) -> List[str]:
        """Return list of validation warnings."""
        return self.warnings.copy()

    def is_valid(self) -> bool:
        """Check if all validations passed without errors."""
        return len(self.errors) == 0


# Convenience functions
def check_required(var_name: str) -> str:
    """Check that a required environment variable is set and return its value."""
    value = os.environ.get(var_name)
    if value is None:
        raise MissingEnvVarError(f"Required environment variable '{var_name}' is not set")
    return value


def check_optional(var_name: str, default: str = "") -> str:
    """Check an optional environment variable and return its value or default."""
    return os.environ.get(var_name, default)


def check_pattern(var_name: str, pattern: str, required: bool = True) -> Optional[str]:
    """Check that an environment variable matches a regex pattern."""
    value = os.environ.get(var_name)
    
    if value is None:
        if required:
            raise MissingEnvVarError(f"Required environment variable '{var_name}' is not set")
        return None
    
    if not re.match(pattern, value):
        raise InvalidEnvVarError(
            f"Environment variable '{var_name}' does not match pattern '{pattern}': {value}"
        )
    
    return value
