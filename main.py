#!/usr/bin/env python3
"""Main module for environment variable checking."""

import os
import sys
from typing import Dict, List, Optional, Tuple, Any


def check_env_var(var_name: str) -> Tuple[bool, Optional[str]]:
    """Check if an environment variable exists and return its value.
    
    Args:
        var_name: Name of the environment variable to check
        
    Returns:
        Tuple of (exists: bool, value: Optional[str])
    """
    value = os.environ.get(var_name)
    return (value is not None, value)


def check_multiple_env_vars(var_names: List[str]) -> Dict[str, Optional[str]]:
    """Check multiple environment variables.
    
    Args:
        var_names: List of environment variable names to check
        
    Returns:
        Dictionary mapping variable names to their values (None if not set)
    """
    return {var_name: os.environ.get(var_name) for var_name in var_names}


def validate_env_var(var_name: str, required: bool = False, 
                     allowed_values: Optional[List[str]] = None) -> Tuple[bool, str]:
    """Validate an environment variable with optional constraints.
    
    Args:
        var_name: Name of the environment variable to validate
        required: Whether the variable must be set
        allowed_values: Optional list of allowed values
        
    Returns:
        Tuple of (is_valid: bool, message: str)
    """
    exists, value = check_env_var(var_name)
    
    if required and not exists:
        return (False, f"Required environment variable '{var_name}' is not set")
    
    if not exists:
        return (True, f"Optional environment variable '{var_name}' is not set")
    
    if allowed_values is not None and value not in allowed_values:
        return (False, f"Environment variable '{var_name}' has invalid value '{value}'. "
                       f"Allowed values: {', '.join(allowed_values)}")
    
    return (True, f"Environment variable '{var_name}' is valid with value '{value}'")


def get_env_with_default(var_name: str, default: str) -> str:
    """Get environment variable value or return default.
    
    Args:
        var_name: Name of the environment variable
        default: Default value if variable is not set
        
    Returns:
        The environment variable value or default
    """
    return os.environ.get(var_name, default)


def list_env_vars(prefix: Optional[str] = None) -> Dict[str, str]:
    """List all environment variables, optionally filtered by prefix.
    
    Args:
        prefix: Optional prefix to filter variable names
        
    Returns:
        Dictionary of matching environment variables
    """
    if prefix:
        return {k: v for k, v in os.environ.items() if k.startswith(prefix)}
    return dict(os.environ)


def main() -> int:
    """Main entry point for the envchk CLI.
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    if len(sys.argv) < 2:
        print("Usage: envchk <variable_name> [variable_name2 ...]")
        print("Checks if the specified environment variables are set.")
        return 1
    
    var_names = sys.argv[1:]
    all_set = True
    
    for var_name in var_names:
        exists, value = check_env_var(var_name)
        if exists:
            print(f"✓ {var_name}={value}")
        else:
            print(f"✗ {var_name} is not set")
            all_set = False
    
    return 0 if all_set else 1


if __name__ == "__main__":
    sys.exit(main())
