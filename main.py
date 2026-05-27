#!/usr/bin/env python3
"""Main module for envchk - environment variable checker."""

import os
import sys
from typing import Dict, List, Optional, Set, Tuple


def parse_env_file(filepath: str) -> Dict[str, str]:
    """Parse .env file and return dictionary of variables.
    
    Args:
        filepath: Path to the .env file
        
    Returns:
        Dictionary mapping variable names to their values
        
    Raises:
        FileNotFoundError: If the file doesn't exist
    """
    env_vars: Dict[str, str] = {}
    
    with open(filepath, 'r') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
                
            # Parse KEY=VALUE format
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                # Remove quotes if present
                if value and value[0] in ('"', "'") and value[-1] == value[0]:
                    value = value[1:-1]
                    
                env_vars[key] = value
            else:
                print(f"Warning: Line {line_num} is not in KEY=VALUE format: {line}", file=sys.stderr)
    
    return env_vars


def check_required_vars(required: List[str], actual: Dict[str, str]) -> Tuple[List[str], List[str]]:
    """Check which required variables are present and which are missing.
    
    Args:
        required: List of required variable names
        actual: Dictionary of actual environment variables
        
    Returns:
        Tuple of (missing_vars, present_vars)
    """
    required_set: Set[str] = set(required)
    actual_set: Set[str] = set(actual.keys())
    
    missing: List[str] = sorted(required_set - actual_set)
    present: List[str] = sorted(required_set & actual_set)
    
    return missing, present


def validate_env_vars(env_vars: Dict[str, str], rules: Optional[Dict[str, any]] = None) -> List[str]:
    """Validate environment variables against optional rules.
    
    Args:
        env_vars: Dictionary of environment variables
        rules: Optional dictionary of validation rules
        
    Returns:
        List of validation error messages
    """
    errors: List[str] = []
    
    if rules is None:
        return errors
    
    for var_name, rule in rules.items():
        if var_name not in env_vars:
            continue
            
        value = env_vars[var_name]
        
        # Check minimum length
        if isinstance(rule, dict) and 'min_length' in rule:
            min_len: int = rule['min_length']
            if len(value) < min_len:
                errors.append(f"{var_name}: value length {len(value)} is less than minimum {min_len}")
        
        # Check pattern matching
        if isinstance(rule, dict) and 'pattern' in rule:
            import re
            pattern: str = rule['pattern']
            if not re.match(pattern, value):
                errors.append(f"{var_name}: value does not match pattern {pattern}")
        
        # Check allowed values
        if isinstance(rule, dict) and 'allowed_values' in rule:
            allowed: List[str] = rule['allowed_values']
            if value not in allowed:
                errors.append(f"{var_name}: value '{value}' not in allowed values {allowed}")
    
    return errors


def print_report(missing: List[str], present: List[str], errors: List[str]) -> None:
    """Print a formatted report of environment variable check results.
    
    Args:
        missing: List of missing required variables
        present: List of present required variables
        errors: List of validation errors
    """
    print("\n=== Environment Variable Check Report ===")
    
    if present:
        print(f"\n✓ Present ({len(present)}):")
        for var in present:
            print(f"  - {var}")
    
    if missing:
        print(f"\n✗ Missing ({len(missing)}):")
        for var in missing:
            print(f"  - {var}")
    
    if errors:
        print(f"\n⚠ Validation Errors ({len(errors)}):")
        for error in errors:
            print(f"  - {error}")
    
    print("\n" + "="*42)


def main() -> int:
    """Main entry point for envchk.
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    # Example usage
    required_vars: List[str] = ['DATABASE_URL', 'API_KEY', 'SECRET_KEY']
    
    # Get current environment variables
    current_env: Dict[str, str] = dict(os.environ)
    
    # Check for missing variables
    missing, present = check_required_vars(required_vars, current_env)
    
    # Define validation rules
    rules: Dict[str, Dict[str, any]] = {
        'API_KEY': {'min_length': 10},
        'SECRET_KEY': {'min_length': 20}
    }
    
    # Validate present variables
    errors: List[str] = validate_env_vars(current_env, rules)
    
    # Print report
    print_report(missing, present, errors)
    
    # Return non-zero if there are missing vars or errors
    if missing or errors:
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
