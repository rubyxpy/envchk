"""Environment variable validators for envchk.

Provides common validation functions for environment variables.
"""

import re
from typing import Callable, Optional


def is_non_empty(value: str) -> bool:
    """Check if value is non-empty after stripping whitespace.
    
    Args:
        value: The string value to validate
        
    Returns:
        True if value is non-empty, False otherwise
    """
    return bool(value.strip())


def is_integer(value: str) -> bool:
    """Check if value is a valid integer.
    
    Args:
        value: The string value to validate
        
    Returns:
        True if value can be converted to integer, False otherwise
    """
    try:
        int(value)
        return True
    except (ValueError, TypeError):
        return False


def is_float(value: str) -> bool:
    """Check if value is a valid float.
    
    Args:
        value: The string value to validate
        
    Returns:
        True if value can be converted to float, False otherwise
    """
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False


def is_boolean(value: str) -> bool:
    """Check if value is a valid boolean string.
    
    Args:
        value: The string value to validate
        
    Returns:
        True if value is a boolean string, False otherwise
    """
    return value.lower() in ('true', 'false', '1', '0', 'yes', 'no', 'on', 'off')


def is_url(value: str) -> bool:
    """Check if value is a valid URL.
    
    Args:
        value: The string value to validate
        
    Returns:
        True if value matches URL pattern, False otherwise
    """
    url_pattern = re.compile(
        r'^https?://'
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
        r'localhost|'
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
        r'(?::\d+)?'
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return bool(url_pattern.match(value))


def is_email(value: str) -> bool:
    """Check if value is a valid email address.
    
    Args:
        value: The string value to validate
        
    Returns:
        True if value matches email pattern, False otherwise
    """
    email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    return bool(email_pattern.match(value))


def is_path(value: str) -> bool:
    """Check if value looks like a file path.
    
    Args:
        value: The string value to validate
        
    Returns:
        True if value matches path pattern, False otherwise
    """
    return bool(value) and ('/' in value or '\\' in value or value.startswith('.'))


def min_length(length: int) -> Callable[[str], bool]:
    """Create a validator that checks minimum string length.
    
    Args:
        length: Minimum required length
        
    Returns:
        Validator function that checks minimum length
    """
    def validator(value: str) -> bool:
        return len(value) >= length
    return validator


def max_length(length: int) -> Callable[[str], bool]:
    """Create a validator that checks maximum string length.
    
    Args:
        length: Maximum allowed length
        
    Returns:
        Validator function that checks maximum length
    """
    def validator(value: str) -> bool:
        return len(value) <= length
    return validator


def matches_pattern(pattern: str) -> Callable[[str], bool]:
    """Create a validator that checks if value matches regex pattern.
    
    Args:
        pattern: Regular expression pattern to match
        
    Returns:
        Validator function that checks pattern match
    """
    compiled_pattern = re.compile(pattern)
    
    def validator(value: str) -> bool:
        return bool(compiled_pattern.match(value))
    return validator


def is_in_set(valid_values: set[str]) -> Callable[[str], bool]:
    """Create a validator that checks if value is in a set of valid values.
    
    Args:
        valid_values: Set of valid values
        
    Returns:
        Validator function that checks membership in set
    """
    def validator(value: str) -> bool:
        return value in valid_values
    return validator


def is_port(value: str) -> bool:
    """Check if value is a valid port number (1-65535).
    
    Args:
        value: The string value to validate
        
    Returns:
        True if value is a valid port number, False otherwise
    """
    try:
        port = int(value)
        return 1 <= port <= 65535
    except (ValueError, TypeError):
        return False
