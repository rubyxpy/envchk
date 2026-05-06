#!/usr/bin/env python3
'''envchk - Validate required environment variables with zero dependencies.'''
import sys
import os
import argparse
import re
from pathlib import Path

def load_env_file(filepath):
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

def validate_value(value, vtype):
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
            return False, 'must be a boolean (true/false, 0/1, yes/no)'
        return True, None
    if vtype == 'url':
        if not re.match(r'^https?://\S+$', value):
            return False, 'must be a valid HTTP(S) URL'
        return True, None
    return False, f'unsupported type: {vtype}'

def main():
    parser = argparse.ArgumentParser(
        prog='envchk',
        description='Validate that required environment variables are set and correctly typed.'
    )
    parser.add_argument('vars', nargs='*', help='Variables to check (e.g., DB_URL PORT:int DEBUG:bool)')
    parser.add_argument('-f', '--file', default='.env', help='Path to .env file to read from (default: .env)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Show status of all checked variables')
    args = parser.parse_args()

    if not args.vars:
        parser.print_help()
        sys.exit(1)

    file_env = load_env_file(args.file)
    # OS environment takes precedence over file
    check_env = {**file_env, **os.environ}

    errors = []
    checked = []

    for var_spec in args.vars:
        if ':' in var_spec:
            var_name, var_type = var_spec.rsplit(':', 1)
        else:
            var_name, var_type = var_spec, 'none'

        if var_name in check_env:
            val = check_env[var_name]
            is_valid, msg = validate_value(val, var_type)
            if is_valid:
                preview = f'{val[:20]}...' if len(val)>20 else val
                checked.append({'var': var_name, 'status': '✅ SET', 'preview': preview})
            else:
                checked.append({'var': var_name, 'status': '❌ INVALID TYPE', 'preview': val})
                errors.append(f'{var_name}: {msg} (got \'{val}\')')
        else:
            checked.append({'var': var_name, 'status': '❌ MISSING', 'preview': '-'})
            errors.append(f'{var_name}: not set')

    if args.verbose:
        for c in checked:
            print(f"{c['status']} {c['var'].ljust(20)} {c['preview']}")

    if errors:
        print('\nValidation failed:', file=sys.stderr)
        for e in errors:
            print(f'  - {e}', file=sys.stderr)
        return 1
    else:
        if not args.verbose:
            print('✅ All environment variables validated successfully.')
        return 0

if __name__ == '__main__':
    sys.exit(main())