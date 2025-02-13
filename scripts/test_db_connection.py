#!/usr/bin/env python3
import socket
import subprocess
import sys
import psycopg2
from urllib.parse import urlparse

def run_command(command):
    """Run a shell command and return its output"""
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error: {e.stderr}"

def test_dns_resolution(hostname):
    """Test DNS resolution for the given hostname"""
    print(f"\n1. Testing DNS resolution for {hostname}...")
    
    # Try socket resolution
    try:
        ip_address = socket.gethostbyname(hostname)
        print(f"Socket resolution successful: {hostname} -> {ip_address}")
    except socket.gaierror as e:
        print(f"Socket resolution failed: {e}")
    
    # Try nslookup
    print("\nNSLookup result:")
    print(run_command(f"nslookup {hostname}"))
    
    # Try ping
    print("\nPing result:")
    print(run_command(f"ping -c 3 {hostname}"))

def test_db_connection(host, port, dbname, user, password):
    """Test PostgreSQL connection"""
    print(f"\n2. Testing database connection to {host}:{port}...")
    
    # Test port connectivity with netcat
    print("\nTesting port connectivity:")
    print(run_command(f"nc -zv {host} {port} 2>&1"))
    
    # Try PostgreSQL connection
    print("\nTesting PostgreSQL connection:")
    try:
        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port
        )
        print("Database connection successful!")
        conn.close()
    except Exception as e:
        print(f"Database connection failed: {e}")

if __name__ == "__main__":
    # Database connection parameters (replace with your actual environment variables)
    DB_HOST = os.getenv('SQL_HOST', 'localhost')
    DB_PORT = os.getenv('SQL_PORT', '5432')
    DB_NAME = os.getenv('SQL_DATABASE', 'blue_sky_db')
    DB_USER = os.getenv('SQL_USER', 'dbmasteruser')
    DB_PASSWORD = os.getenv('SQL_PASSWORD', 'default_password')

    # Run tests
    test_dns_resolution(DB_HOST)
    test_db_connection(DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD)
