#!/usr/bin/env python3
"""
Deployment script for Central University News
This script helps set up the application for production deployment.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return None

def create_env_file():
    """Create .env file from template"""
    env_example = Path('.env.example')
    env_file = Path('.env')
    
    if not env_example.exists():
        print("⚠️  .env.example not found, creating basic .env file...")
        with open(env_file, 'w') as f:
            f.write("""# Django Settings
SECRET_KEY=django-insecure-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=noreply@centralnews.com
""")
    else:
        shutil.copy(env_example, env_file)
        print("✅ .env file created from template")

def install_dependencies():
    """Install Python dependencies"""
    return run_command("pip install -r requirements.txt", "Installing Python dependencies")

def run_migrations():
    """Run database migrations"""
    return run_command("python manage.py makemigrations", "Creating migrations") and \
           run_command("python manage.py migrate", "Running migrations")

def create_superuser():
    """Create a superuser account"""
    print("👤 Creating superuser account...")
    try:
        subprocess.run("python manage.py createsuperuser", shell=True, check=True)
        print("✅ Superuser created successfully")
    except subprocess.CalledProcessError:
        print("⚠️  Superuser creation cancelled or failed")

def collect_static():
    """Collect static files"""
    return run_command("python manage.py collectstatic --noinput", "Collecting static files")

def setup_site_settings():
    """Set up initial site settings"""
    print("⚙️  Setting up site settings...")
    try:
        subprocess.run("python manage.py shell -c \"from newsApp.models import SiteSettings; SiteSettings.get_settings()\"", 
                      shell=True, check=True)
        print("✅ Site settings initialized")
    except subprocess.CalledProcessError:
        print("⚠️  Site settings setup failed")

def create_directories():
    """Create necessary directories"""
    directories = ['logs', 'media', 'staticfiles']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    print("✅ Directories created")

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    # Check if manage.py exists
    if not Path('manage.py').exists():
        print("❌ manage.py not found. Are you in the correct directory?")
        return False
    
    # Check if requirements.txt exists
    if not Path('requirements.txt').exists():
        print("❌ requirements.txt not found")
        return False
    
    print("✅ All requirements met")
    return True

def main():
    """Main deployment function"""
    print("🚀 Starting Central University News deployment...")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        print("❌ Deployment failed due to missing requirements")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Create .env file
    create_env_file()
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Run migrations
    if not run_migrations():
        print("❌ Failed to run migrations")
        sys.exit(1)
    
    # Set up site settings
    setup_site_settings()
    
    # Collect static files
    if not collect_static():
        print("❌ Failed to collect static files")
        sys.exit(1)
    
    # Create superuser
    create_superuser()
    
    print("=" * 50)
    print("🎉 Deployment completed successfully!")
    print("\nNext steps:")
    print("1. Update the .env file with your production settings")
    print("2. Configure your web server (nginx, Apache, etc.)")
    print("3. Set up a production database (PostgreSQL recommended)")
    print("4. Configure email settings")
    print("5. Set up SSL certificates")
    print("6. Run: python manage.py runserver 0.0.0.0:8000")
    print("\nFor production deployment, consider using:")
    print("- Gunicorn as WSGI server")
    print("- Nginx as reverse proxy")
    print("- PostgreSQL as database")
    print("- Redis for caching")
    print("- AWS S3 for file storage")

if __name__ == "__main__":
    main() 