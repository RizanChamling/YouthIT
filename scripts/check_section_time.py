#!/usr/bin/env python3
import psycopg2
import sys

def check_section_time():
    # Database connection parameters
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
            port=DB_PORT
        )
        
        # Create a cursor
        cur = conn.cursor()
        
        # Check Section 1's minimum_time_seconds
        cur.execute('SELECT id, title, minimum_time_seconds FROM course_coursesection WHERE "order" = 1;')
        section = cur.fetchone()
        
        if section:
            print(f"\nSection found:")
            print(f"ID: {section[0]}")
            print(f"Title: {section[1]}")
            print(f"Minimum Time (seconds): {section[2]}")
            print(f"Minimum Time (minutes): {section[2]/60 if section[2] else 0}")
            
            # If minimum_time_seconds is 0 or None, update it to 900 (15 minutes)
            if not section[2]:
                print("\nUpdating minimum_time_seconds to 900 (15 minutes)...")
                cur.execute("""
                    UPDATE course_coursesection 
                    SET minimum_time_seconds = 900 
                    WHERE "order" = 1;
                """)
                conn.commit()
                print("Update successful!")
        else:
            print("Section 1 not found!")
            
        # Close cursor and connection
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    check_section_time()
