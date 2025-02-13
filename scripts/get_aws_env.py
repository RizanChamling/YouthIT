import boto3
import json
from datetime import datetime

def get_lightsail_container_env():
    """Fetch environment variables from AWS Lightsail container service."""
    try:
        # Initialize Lightsail client
        client = boto3.client('lightsail', region_name='us-east-1')
        
        # Get container service details
        response = client.get_container_service_deployments(
            serviceName='blue-sky-online-real-estate-school-web-site-production'
        )
        
        # Get the latest deployment's environment variables
        if response['deployments']:
            latest_deployment = response['deployments'][0]  # Most recent deployment
            containers = latest_deployment.get('containers', {})
            if 'app' in containers:  # Assuming 'app' is your container name
                env_vars = containers['app'].get('environment', {})
                return env_vars
        
        return None
    
    except Exception as e:
        print(f"Error fetching environment variables: {str(e)}")
        return None

def save_env_vars(env_vars, is_aws=True):
    """Save environment variables to a file."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"env_vars_aws_{timestamp}.txt" if is_aws else f"env_vars_reference_{timestamp}.txt"
    
    with open(filename, 'w') as f:
        f.write("# Environment Variables Configuration\n")
        f.write(f"# Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("# Note: Sensitive values are masked for security\n\n")
        
        # Group variables by category
        categories = {
            "Database Configuration": ["SQL_"],
            "Django Settings": ["DJANGO_"],
            "Stripe Integration": ["STRIPE_"]
        }
        
        for category, prefixes in categories.items():
            f.write(f"\n# {category}\n")
            for key, value in sorted(env_vars.items()):
                if any(key.startswith(prefix) for prefix in prefixes):
                    # Mask sensitive values
                    if any(sensitive in key.lower() for sensitive in ['secret', 'password', 'key']):
                        value = '[MASKED]'
                    f.write(f"{key}={value}\n")

def main():
    # Save current reference variables
    reference_vars = {
        'SQL_ENGINE': 'django.db.backends.postgresql',
        'SQL_DATABASE': 'blue_sky_prod',
        'SQL_USER': '[your-prod-db-user]',
        'SQL_HOST': '[your-rds-endpoint]',
        'SQL_PORT': '5432',
        'DJANGO_ENV': 'production',
        'DJANGO_DEBUG': 'False',
        'DJANGO_SECRET_KEY': '[generate a new secure key]',
        'DJANGO_ALLOWED_HOSTS': 'blue-sky-online-real-estate-school-web-site-production.6dm4ymgqhzrdw.us-east-1.cs.amazonlightsail.com',
        'STRIPE_PUBLISHABLE_KEY': '[your-stripe-publishable-key]',
        'STRIPE_SECRET_KEY': '[your-stripe-secret-key]'
    }
    save_env_vars(reference_vars, is_aws=False)
    
    # Fetch and save AWS variables
    aws_vars = get_lightsail_container_env()
    if aws_vars:
        save_env_vars(aws_vars, is_aws=True)
        print("Successfully saved AWS environment variables")
    else:
        print("Failed to fetch AWS environment variables")

if __name__ == "__main__":
    main()
