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
    if vtype == 'bool':
        if value.lower() not in ('true', 'false', '0', '1', 'yes', 'no'):
            return False, 'must be a boolean (true/false/0/1/yes/no)'
        return True, None
    if vtype == 'float':
        try:
            float(value)
            return True, None
        except ValueError:
            return False, 'must be a float'
    if vtype.startswith('regex:'):
        pattern = vtype[6:]
        try:
            if re.match(pattern, value):
                return True, None
            return False, f'must match pattern {pattern}'
        except re.error as e:
            return False, f'invalid regex pattern: {e}'
    return False, f'unknown type: {vtype}'

def check_env(requirements: List[str], env_source: Optional[Dict[str, str]] = None) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    for req in requirements:
        parts = req.split(':', 1)
        varname = parts[0]
        vtype = parts[1] if len(parts) > 1 else 'none'
        
        if env_source is not None:
            value = env_source.get(varname)
        else:
            value = os.environ.get(varname)
        
        if value is None:
            errors.append(f'{varname}: missing')
            continue
        
        valid, error_msg = validate_value(value, vtype)
        if not valid:
            errors.append(f'{varname}: {error_msg}')
    
    return len(errors) == 0, errors

def main() -> int:
    parser = argparse.ArgumentParser(description='Validate required environment variables')
    parser.add_argument('variables', nargs='*', help='Variables to check (format: VAR or VAR:type)')
    parser.add_argument('--file', '-f', help='Load variables from .env file')
    parser.add_argument('--quiet', '-q', action='store_true', help='Suppress output on success')
    args = parser.parse_args()
    
    if not args.variables:
        parser.print_help()
        return 1
    
    env_source: Optional[Dict[str, str]] = None
    if args.file:
        env_source = load_env_file(args.file)
    
    success, errors = check_env(args.variables, env_source)
    
    if not success:
        for error in errors:
            print(f'ERROR: {error}', file=sys.stderr)
        return 1
    
    if not args.quiet:
        print('All environment variables validated successfully')
    return 0

if __name__ == '__main__':
    sys.exit(main())
