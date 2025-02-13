from dotenv import load_dotenv
import os

# Load the production environment file
load_dotenv('.env.prod')

# Print out key environment variables to verify they're loaded
print(f"DJANGO_ENV: {os.getenv('DJANGO_ENV')}")
print(f"SECRET_KEY: {os.getenv('DJANGO_SECRET_KEY')}")
print(f"SQL_HOST: {os.getenv('SQL_HOST')}")
