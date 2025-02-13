import os
import logging.handlers
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from course.models import CourseSection
from django.conf import settings

# Set up logging
logger = logging.getLogger(__name__)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

# File handler for detailed logging
log_dir = os.path.join(settings.BASE_DIR, 'logs')
os.makedirs(log_dir, exist_ok=True)
file_handler = logging.handlers.RotatingFileHandler(
    os.path.join(log_dir, 'section_import.log'),
    maxBytes=524288,  # 512KB
    backupCount=5
)
file_handler.setFormatter(formatter)
file_handler.setLevel(logging.DEBUG)

# Add handler to logger
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)

class SectionImportError(CommandError):
    """Custom error class for section import errors."""
    pass

class Command(BaseCommand):
    help = '''
    Import section content from structured text files.
    
    This command processes section intro and content files and imports them into the database.
    Each section should have both an intro file and a content file.
    
    Example usage:
    python manage.py import_sections --dir /path/to/content/files
    python manage.py import_sections --dry-run  # Validate without importing
    python manage.py import_sections --skip-existing  # Skip already imported sections
    '''

    # Section titles mapping
    SECTION_TITLES = {
        1: "Economy and social impact of real estate",
        2: "Real estate market and analysis",
        3: "Property rights",
        4: "Contracts",
        5: "Deeds",
        6: "Mortgages and deeds of trust",
        7: "Types of mortgages",
        8: "Leases",
        9: "Liens",
        10: "Home ownership",
        11: "Real property and title insurance",
        12: "Investment",
        13: "Taxes in real estate",
        14: "Real estate financing",
        15: "Brokerage and agency contract responsibilities",
        16: "Real estate marketing",
        17: "Real property management",
        18: "Search, examination, and registration of title",
        19: "Title closing",
        20: "Appraisal of residential and income producing property",
        21: "Planning subdivision developments and condominiums",
        22: "Regulatory statutes",
        23: "Housing legislation",
        24: "Fair housing statutes",
        25: "Real Estate Board regulations"
    }

    def add_arguments(self, parser):
        """Add command line arguments."""
        parser.add_argument(
            '--dir',
            type=str,
            help='Directory containing section content files',
            default='/Users/go/Desktop/Blue Sky Web Site/Content and Quizes, Text Files/01 Section Intro and Section Content Text Files Ordered'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Validate files without importing'
        )
        parser.add_argument(
            '--skip-existing',
            action='store_true',
            help='Skip sections that already exist'
        )

    def read_file_content(self, file_path):
        """Read and clean content from a file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read().strip()
            return content
        except Exception as e:
            error_msg = f"Error reading file {os.path.basename(file_path)}: {str(e)}"
            logger.error(error_msg)
            raise SectionImportError(error_msg)

    def get_section_files(self, content_dir, section_number):
        """Get intro and content files for a section."""
        intro_file = None
        content_file = None
        
        for filename in os.listdir(content_dir):
            # Match exact patterns with numeric prefixes
            if f"Section_{section_number}_Intro.txt" in filename:
                intro_file = os.path.join(content_dir, filename)
            elif f"Section_{section_number}_combined.txt" in filename:
                content_file = os.path.join(content_dir, filename)
        
        return intro_file, content_file

    def validate_section_content(self, section_number, intro_content, content):
        """Validate section content."""
        if not intro_content:
            raise SectionImportError(f"Empty intro content for section {section_number}")
        if not content:
            raise SectionImportError(f"Empty content for section {section_number}")

    def create_section_record(self, section_number, intro_content, content):
        """Create or update a section record in the database."""
        try:
            # Create or update section with separate intro and content fields
            section, created = CourseSection.objects.update_or_create(
                order=section_number,
                defaults={
                    'title': self.SECTION_TITLES[section_number],
                    'intro': intro_content,
                    'content': content,
                    'minimum_time_seconds': 900  # 15 minutes default
                }
            )
            
            action = "Created" if created else "Updated"
            logger.info(f"{action} section {section_number}: {section.title}")
            return section, created
            
        except Exception as e:
            error_msg = f"Error creating section {section_number}: {str(e)}"
            logger.error(error_msg)
            raise SectionImportError(error_msg)

    def handle(self, *args, **options):
        content_dir = options['dir']
        dry_run = options['dry_run']
        skip_existing = options['skip_existing']
        
        if not os.path.exists(content_dir):
            raise CommandError(f"Directory not found: {content_dir}")
        
        # Statistics for reporting
        stats = {
            'total_sections': len(self.SECTION_TITLES),
            'successful_imports': 0,
            'failed_sections': [],
            'skipped_sections': []
        }
        
        self.stdout.write("Starting section content import...")
        
        # Process each section
        for section_number in range(1, len(self.SECTION_TITLES) + 1):
            try:
                # Check if section exists
                if skip_existing and CourseSection.objects.filter(order=section_number).exists():
                    self.stdout.write(f"Skipping existing section {section_number}")
                    stats['skipped_sections'].append(section_number)
                    continue
                
                # Get section files
                intro_file, content_file = self.get_section_files(content_dir, section_number)
                
                if not intro_file or not content_file:
                    error_msg = f"Missing files for section {section_number}"
                    logger.error(error_msg)
                    stats['failed_sections'].append((section_number, error_msg))
                    continue
                
                # Read content
                intro_content = self.read_file_content(intro_file)
                content = self.read_file_content(content_file)
                
                # Validate content
                self.validate_section_content(section_number, intro_content, content)
                
                if dry_run:
                    self.stdout.write(f"Validated section {section_number} (dry run)")
                    stats['successful_imports'] += 1
                    continue
                
                # Create/update section record
                with transaction.atomic():
                    section, created = self.create_section_record(
                        section_number, intro_content, content
                    )
                
                stats['successful_imports'] += 1
                action = "Created" if created else "Updated"
                self.stdout.write(
                    self.style.SUCCESS(
                        f"{action} section {section_number}: {section.title}"
                    )
                )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"Error processing section {section_number}: {str(e)}")
                )
                stats['failed_sections'].append((section_number, str(e)))
                continue
        
        # Report statistics
        self.stdout.write("\n=== Import Statistics ===")
        self.stdout.write(f"Total sections to process: {stats['total_sections']}")
        self.stdout.write(f"Successfully processed: {stats['successful_imports']}")
        
        if stats['skipped_sections']:
            self.stdout.write("\nSkipped sections:")
            for section_num in stats['skipped_sections']:
                self.stdout.write(f"  - Section {section_num}")
        
        if stats['failed_sections']:
            self.stdout.write("\nFailed sections:")
            for section_num, error in stats['failed_sections']:
                self.stdout.write(f"  - Section {section_num}: {error}")
