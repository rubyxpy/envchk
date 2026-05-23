#!/usr/bin/env python3
"""envchk - Validate required environment variables with zero dependencies."""
import sys
import os
import argparse
import re
from pathlib import Path
from typing import Dict, Tuple, Optional, List


def load_env_file(filepath: str) -> Dict[str, str]:
    """Load environment variables from a .env file.
    
    Args:
        filepath: Path to the .env file
        
    Returns:
        Dictionary of environment variable key-value pairs
    """
    env = {}
    path = Path(filepath)
    if not path.exists():
        return env
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if '=' in line:
                key, val = line.split('=', 1)
                env[key.strip()] = val.strip().strip("'\"")
    return env


def validate_value(value: str, vtype: str) -> Tuple[bool, Optional[str]]:
    """Validate that a value matches the expected type.
    
    Args:
        value: The value to validate
        vtype: The expected type (str, int, bool, url, email, none)
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    vtype = vtype.lower()
    if vtype in ('none', 'str'):
        return True, None
    if vtype == 'int':
        try:
            int(value)
            return True, None
        except ValueError:
            return False, 'must be an integer'
    if vtype == 'bool':
        if value.lower() not in ('true', 'false', '0', '1', 'yes', 'no'):
            return False, 'must be a boolean (true/false/0/1/yes/no)'
        return True, None
    if vtype == 'url':
        url_pattern = re.compile(r'^https?://[^\s]+$')
        if not url_pattern.match(value):
            return False, 'must be a valid URL starting with http:// or https://'
        return True, None
    if vtype == 'email':
        email_pattern = re.compile(r'^[^@]+@[^@]+\.[^@]+$')
        if not email_pattern.match(value):
            return False, 'must be a valid email address'
        return True, None
    return False, f'unknown type: {vtype}'


def check_env(requirements: List[str], env_file: Optional[str] = None, strict: bool = False) -> Tuple[bool, List[str]]:
    """Check that required environment variables are set and valid.
    
    Args:
        requirements: List of requirement strings in format 'VAR_NAME' or 'VAR_NAME:type'
        env_file: Optional path to .env file to load
        strict: If True, fail on warnings as well
        
    Returns:
        Tuple of (all_valid, error_messages)
    """
    env_vars = dict(os.environ)
    if env_file:
        file_vars = load_env_file(env_file)
        env_vars.update(file_vars)
    
    errors = []
    warnings = []
    
    for req in requirements:
        req = req.strip()
        if not req or req.startswith('#'):
            continue
            
        parts = req.split(':', 1)
        var_name = parts[0].strip()
        var_type = parts[1].strip() if len(parts) > 1 else 'none'
        
        if var_name not in env_vars:
            errors.append(f"❌ {var_name}: not set")
            continue
            
        value = env_vars[var_name]
        if not value:
            warnings.append(f"⚠️  {var_name}: set but empty")
            if strict:
                errors.append(f"❌ {var_name}: set but empty (strict mode)")
            continue
            
        is_valid, error_msg = validate_value(value, var_type)
        if not is_valid:
            errors.append(f"❌ {var_name}: {error_msg}")
        else:
            print(f"✓ {var_name}: OK ({var_type})")
    
    for warning in warnings:
        print(warning)
    
    return len(errors) == 0, errors


def main() -> int:
    """Main entry point for envchk CLI."""
    parser = argparse.ArgumentParser(
        description='Validate required environment variables with zero dependencies.'
    )
    parser.add_argument(
        'requirements',
        nargs='*',
        help='Environment variables to check (format: VAR_NAME or VAR_NAME:type)'
    )
    parser.add_argument(
        '-f', '--file',
        help='Load additional variables from .env file'
    )
    parser.add_argument(
        '-r', '--requirements-file',
        help='Read requirements from a file (one per line)'
    )
    parser.add_argument(
        '-s', '--strict',
        action='store_true',
        help='Fail on warnings (e.g., empty values)'
    )
    
    args = parser.parse_args()
    
    requirements = list(args.requirements)
    
    if args.requirements_file:
        req_path = Path(args.requirements_file)
        if req_path.exists():
            with open(req_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        requirements.append(line)
        else:
            print(f"Error: Requirements file '{args.requirements_file}' not found", file=sys.stderr)
            return 1
    
    if not requirements:
        print("Error: No requirements specified", file=sys.stderr)
        parser.print_help()
        return 1
    
    all_valid, errors = check_env(requirements, args.file, args.strict)
    
    if errors:
        print("\nValidation failed:", file=sys.stderr)
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    
    print("\n✓ All environment variables validated successfully!")
    return 0


if __name__ == '__main__':
    sys.exit(main())
