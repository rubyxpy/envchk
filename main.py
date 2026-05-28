#!/usr/bin/env python3
"""Environment variable checker with comprehensive type hints."""

import os
import sys
from typing import Dict, List, Optional, Set, Tuple, Union


def check_required_vars(required: List[str]) -> Tuple[bool, List[str]]:
    """Check if all required environment variables are set.
    
    Args:
        required: List of required environment variable names
        
    Returns:
        Tuple of (all_present, missing_vars)
    """
    missing: List[str] = []
    for var in required:
        if var not in os.environ or not os.environ[var]:
            missing.append(var)
    return (len(missing) == 0, missing)


def get_env_value(key: str, default: Optional[str] = None) -> Optional[str]:
    """Get environment variable value with optional default.
    
    Args:
        key: Environment variable name
        default: Default value if not found
        
    Returns:
        Environment variable value or default
    """
    return os.environ.get(key, default)


def validate_env_format(key: str, validator: str) -> bool:
    """Validate environment variable format.
    
    Args:
        key: Environment variable name
        validator: Validation type ('url', 'int', 'bool', 'path')
        
    Returns:
        True if validation passes, False otherwise
    """
    value: Optional[str] = os.environ.get(key)
    if value is None:
        return False
    
    if validator == 'int':
        try:
            int(value)
            return True
        except ValueError:
            return False
    elif validator == 'bool':
        return value.lower() in ('true', 'false', '1', '0', 'yes', 'no')
    elif validator == 'url':
        return value.startswith(('http://', 'https://', 'ftp://'))
    elif validator == 'path':
        return os.path.exists(value)
    return False


def get_all_env_vars() -> Dict[str, str]:
    """Get all environment variables as a dictionary.
    
    Returns:
        Dictionary of all environment variables
    """
    return dict(os.environ)


def filter_env_vars(prefix: str) -> Dict[str, str]:
    """Filter environment variables by prefix.
    
    Args:
        prefix: Prefix to filter by
        
    Returns:
        Dictionary of filtered environment variables
    """
    return {k: v for k, v in os.environ.items() if k.startswith(prefix)}


def validate_env_group(group: Dict[str, Union[str, List[str]]]) -> Tuple[bool, List[str]]:
    """Validate a group of environment variables with their expected values.
    
    Args:
        group: Dictionary mapping var names to expected values or list of allowed values
        
    Returns:
        Tuple of (all_valid, failed_vars)
    """
    failed: List[str] = []
    for key, expected in group.items():
        value: Optional[str] = os.environ.get(key)
        if value is None:
            failed.append(key)
            continue
        
        if isinstance(expected, list):
            if value not in expected:
                failed.append(key)
        elif isinstance(expected, str):
            if value != expected:
                failed.append(key)
    
    return (len(failed) == 0, failed)


def export_env_template(required: List[str], output_file: str = '.env.template') -> None:
    """Export a template file for required environment variables.
    
    Args:
        required: List of required environment variable names
        output_file: Output file path
    """
    with open(output_file, 'w') as f:
        f.write('# Environment Variables Template\n')
        f.write('# Copy to .env and fill in values\n\n')
        for var in required:
            current_value: Optional[str] = os.environ.get(var)
            if current_value:
                f.write(f'{var}={current_value}\n')
            else:
                f.write(f'{var}=\n')


def main() -> int:
    """Main entry point for environment checker.
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    required_vars: List[str] = ['DATABASE_URL', 'API_KEY', 'SECRET_KEY']
    success: bool
    missing: List[str]
    
    success, missing = check_required_vars(required_vars)
    
    if not success:
        print(f'Missing required environment variables: {", ".join(missing)}', file=sys.stderr)
        return 1
    
    print('All required environment variables are set!')
    return 0


if __name__ == '__main__':
    sys.exit(main())
