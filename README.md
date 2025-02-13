# web-site-container-code

Versions of this code the web site that will be pushed as Docker containers to aws lightsail container

## Local Development with Docker

### Option A: Using Docker Compose (Recommended)

1. Navigate to your project root (where docker-compose.yml and the Dockerfile are located):
```bash
cd /Users/go/Coding/03-Web-Sites/Blue-Sky-Online-Real-Estate-School
```

2. Build the images (for web and db services) defined in docker-compose.yml:
```bash
docker compose build
```

3. Start the containers (in detached mode):
```bash
docker compose up -d
```

4. Check that the containers are running:
```bash
docker compose ps
```

5. Open your browser at http://localhost:8081 to view your site.






### Testing the web site
    where in the code does it show whether we are in test or 
        or dev mode?
            in the .env file
                it says:
                    DEBUG=1 indicates we're in development mode
                    We're using Stripe TEST keys:
                    STRIPE_PUBLISHABLE_KEY starts with pk_test_
                    STRIPE_SECRET_KEY starts with sk_test_
            in the settings.py
                The environment is determined by DJANGO_ENV = os.getenv('DJANGO_ENV', 'development')
                Debug mode is enabled when DEBUG = os.getenv('DEBUG', '0') == '1' (which is true based on our .env)
                When in debug mode, the database uses a test schema:
                'OPTIONS': {
                'options': '-c search_path=test_schema,public'
                } if DEBUG else {}

# purchase and generating account to test
etailed instructions for testing the Stripe purchase flow and test user credentials:

Test User Credentials: You can create a new account during the purchase process, as the system automatically creates a user account upon successful payment. The credentials will be:
Email: (any test email you want to use)
Password: (you set this during purchase)
Stripe Test Purchase Instructions: a) Go to the payment page b) Fill out the registration form with test data:
First Name: (any test name)
Last Name: (any test name)
Email: (any test email)
Phone: (any test phone)
Password: (create a test password)
c) For the credit card field, use Stripe's test card numbers:

Card Number: 4242 4242 4242 4242 (test successful payment)
Expiry: Any future date (e.g., 12/25)
CVV: Any 3 digits (e.g., 123)
Alternative test scenarios:

For testing declined payments: Use card 4000 0000 0000 0002
For testing 3D Secure: Use card 4000 0000 0000 3220
After successful payment:

The system will automatically create your user account
You'll be logged in automatically
You'll have immediate access to the course content
Would you like me to provide any additional details about specific test scenarios or would you like to proceed with implementing these test instructions?




### Updating Dependencies

When making changes to dependencies then typically reload Docker:
```bash
# docker-compose down
# docker-compose up --build

# run this to build, docker-compose down is not needed when running this command
./scripts/build.sh

```

##  LocalHost
http://localhost:8081


## Run file
cd /Users/go/Coding/03-Websites/Blue-Sky-web-site-container-code

source venv/bin/activate

## or

cd /Users/go/Coding/03-Websites/Blue-Sky-web-site-container-code && source venv/bin/activate


# Combine logs to view timer issue
cat Blue-Sky-web-site-container-code/logs/debug.log Blue-Sky-web-site-container-code/logs/frontend.log > Blue-Sky-web-site-container-code/logs/combined_logs.txt

### updating git

# Check your status (just for confirmation)
git status

# Add all changed files
git add .

# Commit your changes
git commit -m "message with commit changes"

# Pull latest changes from the remote
git pull origin 'branch name here'

# Push your local commits to remote
git push origin 'branch name here'


## OR, combined
git status && git add . && git commit -m "Stable" && git push origin v0.022-branch


# run this to build, docker-compose down is not needed when running this command
./scripts/build.sh


