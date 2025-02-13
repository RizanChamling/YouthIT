#!/usr/bin/env python3
import psycopg2
from psycopg2.extras import RealDictCursor

def inspect_schema():
    """Inspect the database schema for quiz-related tables"""
    DB_HOST = "ls-ba99ee1830d7eb341e7acf8bed8c21413b6818d1.czwyaeueqb52.us-east-1.rds.amazonaws.com"
    DB_PORT = "5432"
    DB_NAME = "blue_sky_db"
    DB_USER = "dbmasteruser"
    DB_PASSWORD = "YamLSafe2025S3cur37!"
    
    try:
        # Connect to the database
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
            cursor_factory=RealDictCursor
        )
        
        # Create a cursor
        cur = conn.cursor()
        
        # Query to get quiz-related table information
        cur.execute("""
            SELECT 
                table_name, 
                column_name, 
                data_type,
                is_nullable,
                column_default
            FROM information_schema.columns 
            WHERE table_name IN ('course_quiz', 'course_question', 'course_choice', 'course_coursesection')
            ORDER BY table_name, ordinal_position;
        """)
        
        schema_info = cur.fetchall()
        
        # Query to get sample data counts
        tables = ['course_quiz', 'course_question', 'course_choice', 'course_coursesection']
        counts = {}
        for table in tables:
            cur.execute(f"SELECT COUNT(*) as count FROM {table};")
            counts[table] = cur.fetchone()['count']
        
        # Print schema information
        print("\nDatabase Schema:")
        print("================")
        current_table = None
        for col in schema_info:
            if col['table_name'] != current_table:
                current_table = col['table_name']
                print(f"\n{current_table} ({counts[current_table]} records):")
                print("-" * (len(current_table) + 15))
            print(f"  {col['column_name']}: {col['data_type']} "
                  f"({'NOT NULL' if col['is_nullable'] == 'NO' else 'NULL'})")
        
        # Get sample quiz structure
        print("\nSample Quiz Structure:")
        print("=====================")
        cur.execute("""
            SELECT 
                q.id as quiz_id,
                q.title as quiz_title,
                q.is_final,
                COUNT(DISTINCT qu.id) as question_count,
                COUNT(DISTINCT c.id) as total_choices
            FROM course_quiz q
            LEFT JOIN course_question qu ON qu.quiz_id = q.id
            LEFT JOIN course_choice c ON c.question_id = qu.id
            GROUP BY q.id, q.title, q.is_final
            LIMIT 5;
        """)
        
        sample_quizzes = cur.fetchall()
        for quiz in sample_quizzes:
            print(f"\nQuiz: {quiz['quiz_title']}")
            print(f"  Is Final: {quiz['is_final']}")
            print(f"  Questions: {quiz['question_count']}")
            print(f"  Total Choices: {quiz['total_choices']}")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_schema()
