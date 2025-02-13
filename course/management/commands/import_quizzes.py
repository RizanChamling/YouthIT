import os
import re
import argparse
import logging.handlers
from striprtf.striprtf import rtf_to_text
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify
from course.models import CourseSection, Quiz, Question, Choice
from django.conf import settings

# Pre-compile regex patterns
QUESTION_PATTERN = re.compile(r'^Question\s*\d+\s*:', re.IGNORECASE)
ANSWER_LETTER_PATTERN = re.compile(r'^(?:Answer:\s*)?([A-D])[)\s]')
CHOICE_PATTERN = re.compile(r'^([A-D])\)(.*)')
WHITESPACE_PATTERN = re.compile(r'\s+')
SPECIAL_CHARS_PATTERN = re.compile(r'[\xa0\u200b\ufeff\u2028\u2029\u8232]')
RTF_CONTROL_PATTERN = re.compile(r'\\[a-zA-Z]+(-?\d+)?[ ]?')
SECTION_NUMBER_PATTERN = re.compile(r'Section (\d+)')
ANSWER_PATTERNS = [
    re.compile(r'^([A-D])$'),  # Just the letter
    re.compile(r'^\(([A-D])\)$'),  # Letter in parentheses
    re.compile(r'^([A-D])[)\s].*'),  # Letter at start
    re.compile(r'.*\(([A-D])\).*'),  # Letter in parentheses anywhere
    re.compile(r'^Answer:\s*([A-D])[)\s].*')  # Answer: prefix with letter
]

# Set up logging
logger = logging.getLogger(__name__)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

# File handler for detailed logging
log_dir = os.path.join(settings.BASE_DIR, 'logs')
os.makedirs(log_dir, exist_ok=True)
file_handler = logging.handlers.RotatingFileHandler(
    os.path.join(log_dir, 'quiz_import.log'),
    maxBytes=524288,  # 512KB
    backupCount=5
)
file_handler.setFormatter(formatter)
file_handler.setLevel(logging.DEBUG)

# Add handler to logger
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)

class QuizImportError(CommandError):
    """Custom error class for quiz import errors."""
    pass

class Command(BaseCommand):
    help = '''
    Import quizzes from structured text files.
    
    This command processes quiz files in TXT or RTF format and imports them into the database.
    Each file should contain one or more questions in the following format:
    
    Question n:
    [Question text]
    A) [Choice text]
    B) [Choice text]
    C) [Choice text]
    D) [Choice text]
    Answer: [A/B/C/D] or [Full answer text]
    
    File naming conventions:
    - Section quizzes: "Section N, X Quiz Questions - Structured.rtf"
    - Final exams: "Final Exam, [National/State] Exam Questions, N Questions - Structured.txt"
    
    Example usage:
    python manage.py import_quizzes --dir /path/to/quiz/files
    python manage.py import_quizzes --dry-run  # Validate without importing
    python manage.py import_quizzes --skip-existing  # Skip already imported quizzes
    '''

    def add_arguments(self, parser):
        """Add command line arguments."""
        parser.add_argument(
            '--dir',
            type=str,
            help='Directory containing quiz files',
            default='/Users/go/Desktop/Blue Sky Web Site/Content and Quizes, Text Files/Attachment 5, Questions, Final Exam and Quizes per Module copy/Structured for Parsing to upload to postgresql aws database'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Validate files without importing'
        )
        parser.add_argument(
            '--skip-existing',
            action='store_true',
            help='Skip quizzes that already exist'
        )

    def strip_rtf(self, content):
        """Convert RTF to plain text using striprtf library."""
        try:
            # Convert RTF to plain text
            plain_text = rtf_to_text(content)
            logger.debug("RTF conversion completed")
            
            # Log sample of raw content
            sample_lines = plain_text.split('\n')[:10]
            logger.debug("Sample of raw content:")
            for line in sample_lines:
                logger.debug(f"RAW: {repr(line)}")
            
            # Replace Unicode line breaks and normalize line endings
            plain_text = SPECIAL_CHARS_PATTERN.sub('\n', plain_text)
            plain_text = plain_text.replace('\r\n', '\n').replace('\r', '\n')
            
            # Process the text line by line
            lines = []
            current_lines = []
            in_question = False
            
            for line in plain_text.split('\n'):
                line = line.strip()
                if not line:
                    if current_lines:
                        lines.append(' '.join(current_lines))
                        current_lines = []
                    continue
                
                # Check for question markers
                if QUESTION_PATTERN.match(line):
                    logger.debug(f"Found question marker: {line}")
                    if current_lines:
                        lines.append(' '.join(current_lines))
                    lines.append(line)
                    current_lines = []
                    in_question = True
                    continue
                
                # Check for choice or answer markers
                if CHOICE_PATTERN.match(line) or line.startswith('Answer:'):
                    if current_lines:
                        lines.append(' '.join(current_lines))
                        current_lines = []
                    lines.append(line)
                    continue
                
                # Handle continuation lines
                if in_question:
                    if not current_lines and not any(line.startswith(prefix) for prefix in ['A)', 'B)', 'C)', 'D)', 'Answer:']):
                        current_lines.append(line)
                    elif current_lines:
                        current_lines.append(line)
            
            # Add any remaining lines
            if current_lines:
                lines.append(' '.join(current_lines))
            
            # Join with newlines and ensure questions are properly separated
            result = []
            for i, line in enumerate(lines):
                result.append(line)
                if line.startswith('Answer:') and i < len(lines) - 1:
                    result.append('')
            
            final_text = '\n'.join(result)
            
            # Log sample of processed content
            logger.debug("Sample of processed content:")
            for line in final_text.split('\n')[:10]:
                logger.debug(f"PROCESSED: {line}")
            
            return final_text
            
        except Exception as e:
            logger.error(f"Error stripping RTF: {str(e)}")
            raise QuizImportError(f"Failed to process RTF content: {str(e)}")

    def clean_text(self, text):
        """Clean up text by normalizing whitespace and removing special characters."""
        # Remove special characters
        text = SPECIAL_CHARS_PATTERN.sub(' ', text)
        # Normalize whitespace
        text = WHITESPACE_PATTERN.sub(' ', text)
        return text.strip()

    def normalize_text(self, text):
        """Normalize text for comparison purposes."""
        if not text:
            return ''
        # Convert to lowercase
        text = text.lower()
        # Remove punctuation and normalize whitespace
        text = re.sub(r'[^\w\s]', '', text)
        return WHITESPACE_PATTERN.sub(' ', text).strip()

    def parse_question_file(self, file_path, validate_only=False):
        """Parse a question file and return structured data."""
        questions = []
        current_question = None
        filename = os.path.basename(file_path)

        try:
            # Read and process file content
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                logger.debug(f"Reading file: {filename}")

            # Handle RTF files
            if file_path.lower().endswith('.rtf'):
                content = self.strip_rtf(content)

            # Process content
            current_question = None
            question_text_lines = []
            line_number = 0
            
            for line in content.split('\n'):
                line_number += 1
                line = self.clean_text(line)
                if not line:
                    continue

                # New question
                if QUESTION_PATTERN.match(line):
                    if current_question and current_question['text']:
                        try:
                            self.validate_question(current_question, file_path)
                            questions.append(current_question)
                        except QuizImportError as e:
                            logger.error(f"Invalid question in {filename} at line {line_number-1}: {str(e)}")
                            if not validate_only:
                                raise
                    
                    current_question = {
                        'text': '',
                        'choices': [],
                        'correct_answer': None,
                        'line_number': line_number
                    }
                    question_text_lines = []
                    continue

                if not current_question:
                    continue

                # Process line based on content
                choice_match = CHOICE_PATTERN.match(line)
                if choice_match:
                    # If we were collecting question text, join it now
                    if question_text_lines:
                        current_question['text'] = ' '.join(question_text_lines)
                        question_text_lines = []
                    # Store the choice with its letter
                    letter, text = choice_match.groups()
                    current_question['choices'].append((letter, text.strip()))
                elif line.startswith('Answer:'):
                    answer_text = line.replace('Answer:', '').strip()
                    current_question['correct_answer'] = answer_text
                elif not current_question['text'] and not current_question['choices']:
                    # Collect question text lines until we hit choices
                    question_text_lines.append(line)

            # Add the last question
            if current_question and (question_text_lines or current_question['text']):
                if question_text_lines:
                    current_question['text'] = ' '.join(question_text_lines)
                try:
                    self.validate_question(current_question, file_path)
                    questions.append(current_question)
                except QuizImportError as e:
                    logger.error(f"Invalid question in {filename} at line {current_question['line_number']}: {str(e)}")
                    if not validate_only:
                        raise

            logger.info(f"Successfully parsed {len(questions)} questions from {filename}")
            return questions

        except Exception as e:
            error_msg = f"Error parsing file {filename}: {str(e)}"
            logger.error(error_msg)
            if validate_only:
                return None
            raise QuizImportError(error_msg)

    def get_answer_letter(self, answer_text):
        """Extract answer letter (A, B, C, D) from answer text."""
        # Remove 'Answer:' prefix if present
        clean_answer = answer_text.replace('Answer:', '').strip()
        
        # Try each pattern
        for pattern in ANSWER_PATTERNS:
            match = pattern.search(clean_answer)
            if match:
                letter = match.group(1)
                logger.debug(f"Found answer letter {letter} using pattern {pattern.pattern}")
                return letter
        
        # Log failure
        logger.debug(f"Could not extract answer letter from: {answer_text}")
        return None

    def validate_question(self, question, file_path):
        """Validate a single question's structure and content."""
        filename = os.path.basename(file_path)
        
        # Log question structure for debugging
        logger.debug(f"\nValidating question in {filename}:")
        logger.debug(f"Text: {question['text']}")
        logger.debug("Choices:")
        for letter, text in question['choices']:
            logger.debug(f"  {letter}) {text}")
        logger.debug(f"Answer: {question['correct_answer']}")
        
        if not question['text']:
            raise QuizImportError(f"Question missing text in {filename}")
        
        if len(question['choices']) != 4:
            raise QuizImportError(f"Question has {len(question['choices'])} choices (expected 4) in {filename}")
        
        if not question['correct_answer']:
            raise QuizImportError(f"Question missing correct answer in {filename}")
        
        # Get the answer letter
        answer_letter = self.get_answer_letter(question['correct_answer'])
        if answer_letter:
            # Verify the letter corresponds to a choice
            choice_letters = [letter for letter, _ in question['choices']]
            if answer_letter not in choice_letters:
                raise QuizImportError(f"Answer letter {answer_letter} does not match any choice in {filename}")
        else:
            # If no letter found, try full text matching
            normalized_answer = self.normalize_text(question['correct_answer'])
            normalized_choices = [self.normalize_text(text) for _, text in question['choices']]
            
            logger.debug("Normalized text comparison:")
            logger.debug(f"Answer: {normalized_answer}")
            logger.debug("Choices:")
            for choice in normalized_choices:
                logger.debug(f"  {choice}")
            
            if normalized_answer not in normalized_choices:
                raise QuizImportError(f"Could not determine correct answer in {filename}")

    def create_quiz_records(self, file_path, questions_data):
        """Create quiz and related records in the database."""
        file_name = os.path.basename(file_path)
        logger.info(f"Creating quiz records for {file_name}")
        
        with transaction.atomic():
            try:
                # Determine if it's a final exam or section quiz
                is_final = 'Final Exam' in file_name
                
                if is_final:
                    # Create final exam quiz
                    quiz_title = 'National Final Exam' if 'National' in file_name else 'State Final Exam'
                    logger.debug(f"Creating final exam quiz: {quiz_title}")
                    quiz = Quiz.objects.create(
                        title=quiz_title,
                        is_final=True,
                        passing_score=70  # Default passing score
                    )
                else:
                    # Extract section number
                    section_match = SECTION_NUMBER_PATTERN.match(file_name)
                    if not section_match:
                        error_msg = f"Invalid file name format: {file_name}"
                        logger.error(error_msg)
                        raise QuizImportError(error_msg)
                    
                    section_num = int(section_match.group(1))
                    logger.debug(f"Creating/getting section {section_num}")
                    
                    # Create or get section
                    section = CourseSection.objects.get_or_create(
                        order=section_num,
                        defaults={'title': f'Section {section_num}'}
                    )[0]
                    
                    # Create section quiz
                    logger.debug(f"Creating quiz for section {section_num}")
                    quiz = Quiz.objects.create(
                        section=section,
                        title=f'Section {section_num} Quiz',
                        is_final=False,
                        passing_score=70
                    )

                # Create questions and choices
                for q_data in questions_data:
                    logger.debug(f"Creating question: {q_data['text'][:50]}...")
                    question = Question.objects.create(
                        quiz=quiz,
                        text=q_data['text']
                    )
                    
                    # Get the answer letter
                    answer_letter = self.get_answer_letter(q_data['correct_answer'])
                    if answer_letter:
                        logger.debug(f"Answer letter found: {answer_letter}")
                    
                    # Create choices
                    for letter, text in q_data['choices']:
                        if answer_letter:
                            is_correct = letter == answer_letter
                        else:
                            # Fallback to text matching
                            is_correct = self.normalize_text(q_data['correct_answer']) == self.normalize_text(text)
                        
                        Choice.objects.create(
                            question=question,
                            text=text,
                            is_correct=is_correct
                        )
                        logger.debug(f"Created choice {letter}: {text[:30]}... (correct: {is_correct})")
                
                logger.info(f"Successfully created quiz with {len(questions_data)} questions")
                return quiz
                
            except Exception as e:
                error_msg = f"Error creating quiz records for {file_name}: {str(e)}"
                logger.error(error_msg)
                raise QuizImportError(error_msg) from e

    def handle(self, *args, **options):
        quiz_dir = options['dir']
        dry_run = options['dry_run']
        skip_existing = options['skip_existing']
        
        if not os.path.exists(quiz_dir):
            raise CommandError(f"Directory not found: {quiz_dir}")
        
        # Statistics for reporting
        stats = {
            'total_files': 0,
            'successful_imports': 0,
            'failed_files': [],
            'skipped_files': [],
            'total_questions': 0
        }
        
        # First pass: validate all files
        self.stdout.write("Validating files...")
        files_to_process = []
        
        for filename in os.listdir(quiz_dir):
            if not filename.endswith(('.txt', '.rtf')):
                continue
                
            if filename == 'Quiz Structured Format.rtf':
                continue
                
            file_path = os.path.join(quiz_dir, filename)
            stats['total_files'] += 1
            
            try:
                # Check if quiz already exists
                if skip_existing:
                    is_final = 'Final Exam' in filename
                    if is_final:
                        quiz_title = 'National Final Exam' if 'National' in filename else 'State Final Exam'
                        if Quiz.objects.filter(title=quiz_title, is_final=True).exists():
                            self.stdout.write(f"Skipping existing quiz: {filename}")
                            stats['skipped_files'].append(filename)
                            continue
                    else:
                        section_match = re.match(r'Section (\d+)', filename)
                        if section_match:
                            section_num = int(section_match.group(1))
                            if Quiz.objects.filter(section__order=section_num, is_final=False).exists():
                                self.stdout.write(f"Skipping existing quiz: {filename}")
                                stats['skipped_files'].append(filename)
                                continue
                
                # Validate file
                questions = self.parse_question_file(file_path, validate_only=True)
                if questions:
                    files_to_process.append((file_path, filename, len(questions)))
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Validation failed for {filename}: {str(e)}"))
                stats['failed_files'].append((filename, str(e)))
                continue
        
        if dry_run:
            self.report_stats(stats, files_to_process)
            return
        
        # Second pass: import validated files
        self.stdout.write("\nImporting validated files...")
        
        for file_path, filename, question_count in files_to_process:
            try:
                self.stdout.write(f"Processing {filename}...")
                questions_data = self.parse_question_file(file_path)
                
                # Create database records
                with transaction.atomic():
                    self.create_quiz_records(file_path, questions_data)
                
                stats['successful_imports'] += 1
                stats['total_questions'] += question_count
                self.stdout.write(self.style.SUCCESS(f"Successfully imported {filename} ({question_count} questions)"))
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error importing {filename}: {str(e)}"))
                stats['failed_files'].append((filename, str(e)))
                continue
        
        self.report_stats(stats)

    def report_stats(self, stats, files_to_process=None):
        """Report import statistics."""
        self.stdout.write("\n=== Import Statistics ===")
        self.stdout.write(f"Total files found: {stats['total_files']}")
        
        if files_to_process is not None:
            self.stdout.write(f"Files validated successfully: {len(files_to_process)}")
            total_questions = sum(count for _, _, count in files_to_process)
            self.stdout.write(f"Total questions to import: {total_questions}")
        else:
            self.stdout.write(f"Successfully imported: {stats['successful_imports']}")
            self.stdout.write(f"Total questions imported: {stats['total_questions']}")
        
        if stats['skipped_files']:
            self.stdout.write("\nSkipped files:")
            for filename in stats['skipped_files']:
                self.stdout.write(f"  - {filename}")
        
        if stats['failed_files']:
            self.stdout.write("\nFailed files:")
            for filename, error in stats['failed_files']:
                self.stdout.write(f"  - {filename}: {error}")
