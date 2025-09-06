#!/usr/bin/env python3
"""
Generate secure keys for the application
"""
import secrets
import base64

# Generate a secure secret key
secret_key = base64.b64encode(secrets.token_bytes(32)).decode('utf-8')
api_key_salt = base64.b64encode(secrets.token_bytes(16)).decode('utf-8')

print(f"SECRET_KEY={secret_key}")
print(f"API_KEY_SALT={api_key_salt}")
