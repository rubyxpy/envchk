#!/usr/bin/env python3
'''envchk - Validate required environment variables with zero dependencies.'''
import sys
import os
import argparse
import re
from pathlib import Path
from typing import Dict, Tuple, Optional, List

def load_env_file(filepath: str) -> Dict[str, str]:
    env: Dict[str, str] = {}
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
    vtype = vtype.lower()
    if vtype in ('none', 'str'):
        return True, None
    if vtype == 'int':
        try:
            int(value)
            return True, None
        except ValueError:
            return False, 'must be an integer'
    if vtype == 'float':
        try:
            float(value)
            return True, None
        except ValueError:
            return False, 'must be a float'
    if vtype == 'bool':
        if value.lower() in ('true', 'false', '1', '0', 'yes', 'no'):
            return True, None
        return False, 'must be a boolean (true/false/yes/no/1/0)'
    if vtype.startswith('regex:'):
        pattern = vtype[6:]
        try:
            if re.match(pattern, value):
                return True, None
            return False, f'must match pattern {pattern}'
        except re.error as e:
            return False, f'invalid regex pattern: {e}'
    return False, f'unknown type: {vtype}'

def check_env_vars(required: List[Tuple[str, str]], env_sources: List[Dict[str, str]]) -> List[str]:
    errors: List[str] = []
    for var_name, var_type in required:
        value: Optional[str] = None
        for source in env_sources:
            if var_name in source:
                value = source[var_name]
                break
        if value is None:
            errors.append(f'{var_name}: missing')
            continue
        valid, error_msg = validate_value(value, var_type)
        if not valid:
            errors.append(f'{var_name}: {error_msg}')
    return errors

def parse_requirements(filepath: str) -> List[Tuple[str, str]]:
    requirements: List[Tuple[str, str]] = []
    path = Path(filepath)
    if not path.exists():
        return requirements
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if ':' in line:
                var_name, var_type = line.split(':', 1)
                requirements.append((var_name.strip(), var_type.strip()))
            else:
                requirements.append((line, 'str'))
    return requirements

def main() -> int:
    parser = argparse.ArgumentParser(
        description='Validate required environment variables'
    )
    parser.add_argument(
        '-r', '--requirements',
        default='.envchk',
        help='Path to requirements file (default: .envchk)'
    )
    parser.add_argument(
        '-e', '--env-file',
        action='append',
        dest='env_files',
        help='Load variables from .env file(s)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Show verbose output'
    )
    args = parser.parse_args()
    
    requirements = parse_requirements(args.requirements)
    if not requirements:
        print(f'No requirements found in {args.requirements}', file=sys.stderr)
        return 1
    
    env_sources: List[Dict[str, str]] = [os.environ]
    if args.env_files:
        for env_file in args.env_files:
            env_sources.insert(0, load_env_file(env_file))
    
    errors = check_env_vars(requirements, env_sources)
    
    if errors:
        print('Environment validation failed:', file=sys.stderr)
        for error in errors:
            print(f'  ✗ {error}', file=sys.stderr)
        return 1
    
    if args.verbose:
        print('Environment validation passed:')
        for var_name, _ in requirements:
            print(f'  ✓ {var_name}')
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
