#!/usr/bin/env python3
'''Unit tests for envchk functionality.'''
import unittest
import tempfile
import os
from pathlib import Path
from main import load_env_file, validate_value


class TestLoadEnvFile(unittest.TestCase):
    '''Test cases for load_env_file function.'''

    def test_load_nonexistent_file(self):
        '''Should return empty dict for nonexistent file.'''
        result = load_env_file('/nonexistent/file.env')
        self.assertEqual(result, {})

    def test_load_basic_env_file(self):
        '''Should parse basic key=value pairs.'''
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.env') as f:
            f.write('API_KEY=secret123\n')
            f.write('DATABASE_URL=postgres://localhost\n')
            fname = f.name
        
        try:
            result = load_env_file(fname)
            self.assertEqual(result['API_KEY'], 'secret123')
            self.assertEqual(result['DATABASE_URL'], 'postgres://localhost')
        finally:
            os.unlink(fname)

    def test_ignore_comments_and_empty_lines(self):
        '''Should skip comments and empty lines.'''
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.env') as f:
            f.write('# This is a comment\n')
            f.write('\n')
            f.write('KEY=value\n')
            f.write('  \n')
            fname = f.name
        
        try:
            result = load_env_file(fname)
            self.assertEqual(len(result), 1)
            self.assertEqual(result['KEY'], 'value')
        finally:
            os.unlink(fname)

    def test_strip_quotes(self):
        '''Should strip single and double quotes from values.'''
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.env') as f:
            f.write('SINGLE=\'quoted\'\n')
            f.write('DOUBLE="quoted"\n')
            fname = f.name
        
        try:
            result = load_env_file(fname)
            self.assertEqual(result['SINGLE'], 'quoted')
            self.assertEqual(result['DOUBLE'], 'quoted')
        finally:
            os.unlink(fname)

    def test_handle_equals_in_value(self):
        '''Should handle = character within value.'''
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.env') as f:
            f.write('URL=https://example.com?param=value\n')
            fname = f.name
        
        try:
            result = load_env_file(fname)
            self.assertEqual(result['URL'], 'https://example.com?param=value')
        finally:
            os.unlink(fname)


class TestValidateValue(unittest.TestCase):
    '''Test cases for validate_value function.'''

    def test_validate_none_type(self):
        '''None type should always pass.'''
        valid, error = validate_value('anything', 'none')
        self.assertTrue(valid)
        self.assertIsNone(error)

    def test_validate_str_type(self):
        '''String type should always pass.'''
        valid, error = validate_value('test string', 'str')
        self.assertTrue(valid)
        self.assertIsNone(error)

    def test_validate_int_valid(self):
        '''Valid integers should pass.'''
        valid, error = validate_value('123', 'int')
        self.assertTrue(valid)
        self.assertIsNone(error)
        
        valid, error = validate_value('-456', 'int')
        self.assertTrue(valid)
        self.assertIsNone(error)

    def test_validate_int_invalid(self):
        '''Invalid integers should fail.'''
        valid, error = validate_value('not_a_number', 'int')
        self.assertFalse(valid)
        self.assertIsNotNone(error)
        
        valid, error = validate_value('12.34', 'int')
        self.assertFalse(valid)
        self.assertIsNotNone(error)

    def test_case_insensitive_types(self):
        '''Type validation should be case-insensitive.'''
        valid, _ = validate_value('test', 'STR')
        self.assertTrue(valid)
        
        valid, _ = validate_value('123', 'INT')
        self.assertTrue(valid)


if __name__ == '__main__':
    unittest.main()
