from flask import Flask, render_template_string, redirect, url_for, request, jsonify
from datetime import datetime
import psycopg2
import psycopg2.extras

app = Flask(__name__)

# Database configuration
DB_CONFIG = {
    'dbname': 'blue_sky_db',
    'user': 'dbmasteruser',
    'password': 'YamLSafe2025S3cur37!',
    'host': 'ls-ba99ee1830d7eb341e7acf8bed8c21413b6818d1.czwyaeueqb52.us-east-1.rds.amazonaws.com',
    'port': '5432'
}

def get_section_data():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    
    try:
        # Get all sections ordered by their order field
        cur.execute("""
            SELECT id, title, intro, content, "order" 
            FROM course_coursesection 
            ORDER BY "order"
        """)
        sections = [dict(row) for row in cur.fetchall()]
        return sections
    finally:
        cur.close()
        conn.close()

# Function to identify duplicate quizzes
def find_duplicate_quizzes(quizzes):
    # Group quizzes by title
    title_groups = {}
    for quiz in quizzes:
        title = quiz['title']
        if title not in title_groups:
            title_groups[title] = []
        title_groups[title].append(quiz)
    
    # Return only the groups that have duplicates
    return {title: group for title, group in title_groups.items() if len(group) > 1}

# HTML template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Quiz and Content Viewer</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        .quiz-content { display: none; }
        .correct-answer { color: green; font-weight: bold; }
        .quiz-header { cursor: pointer; }
        .quiz-container { margin-bottom: 20px; }
        .duplicate-group { background-color: #fff3cd; padding: 15px; margin-bottom: 20px; border-radius: 5px; }
    </style>
</head>
<body>
    <div class="container mt-4">
        <h1 class="mb-4">Quiz and Content Viewer</h1>
        
        <!-- View Toggle Buttons -->
        <div class="btn-group mb-4" role="group">
            <button type="button" class="btn btn-primary" onclick="showView('quizzes')">View Quizzes</button>
            <button type="button" class="btn btn-secondary" onclick="showView('sections')">View Sections</button>
        </div>

        <!-- Sections View -->
        <div id="sectionsView" style="display: none;">
            <div class="alert alert-info">
                Total Sections: {{ sections|length }}
            </div>
            
            {% for section in sections %}
            <div class="section-container card mb-3">
                <div class="card-header section-header" onclick="toggleSection('section{{ section.id }}')">
                    <h5 class="mb-0">Section {{ section.order }}: {{ section.title }}</h5>
                </div>
                
                <div id="section{{ section.id }}" class="section-content card-body" style="display: none;">
                    {% if section.intro %}
                    <div class="section-intro mb-3">
                        <h6 class="text-muted">Introduction:</h6>
                        <div>{{ section.intro }}</div>
                    </div>
                    {% endif %}
                    
                    {% if section.content %}
                    <div class="section-main-content">
                        <h6 class="text-muted">Content:</h6>
                        <div>{{ section.content }}</div>
                    </div>
                    {% endif %}
                </div>
            </div>
            {% endfor %}
        </div>

        <!-- Quizzes View -->
        <div id="quizzesView">
            <!-- Duplicate Quizzes Section -->
        {% if duplicate_groups %}
        <div class="alert alert-warning">
            <h4>⚠️ Duplicate Quizzes Detected</h4>
            {% for title, group in duplicate_groups.items() %}
            <div class="duplicate-group">
                <h5>{{ title }}</h5>
                <div class="table-responsive">
                    <table class="table table-sm">
                        <thead>
                            <tr>
                                <th>Quiz ID</th>
                                <th>Questions</th>
                                <th>Section</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for quiz in group %}
                            <tr>
                                <td>{{ quiz.id }}</td>
                                <td>{{ quiz.questions|length }}</td>
                                <td>{{ quiz.section_title or 'No Section' }}</td>
                                <td>
                                    <button class="btn btn-danger btn-sm" 
                                            onclick="confirmDelete({{ quiz.id }}, '{{ quiz.title|replace("'", "\\'") }}')">
                                        Delete
                                    </button>
                                </td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
            </div>
            {% endfor %}
        </div>
        {% endif %}
        
        <div class="alert alert-info">
            Total Quizzes: {{ quizzes|length }}
        </div>
        
        {% for quiz in quizzes %}
        <div class="quiz-container card">
            <div class="card-header quiz-header" onclick="toggleQuiz('quiz{{ quiz.id }}')">
                <h5 class="mb-0">
                    {{ quiz.title }}
                    {% if quiz.section_title %}
                    <small class="text-muted">(Section: {{ quiz.section_title }})</small>
                    {% endif %}
                </h5>
                <small>Questions: {{ quiz.questions|length }}</small>
            </div>
            
            <div id="quiz{{ quiz.id }}" class="quiz-content card-body">
                {% for question in quiz.questions %}
                <div class="question-container mb-4">
                    <p class="fw-bold">Q{{ loop.index }}. {{ question.text }}</p>
                    <ul class="list-unstyled ms-4">
                    {% for choice in question.choices %}
                        <li class="{% if choice.is_correct %}correct-answer{% endif %}">
                            {{ choice.text }}
                            {% if choice.is_correct %}✓{% endif %}
                        </li>
                    {% endfor %}
                    </ul>
                </div>
                {% endfor %}
            </div>
        </div>
        {% endfor %}
    </div>

    <script>
        // Show/hide views
        function showView(viewType) {
            const quizzesView = document.getElementById('quizzesView');
            const sectionsView = document.getElementById('sectionsView');
            const [quizzesBtn, sectionsBtn] = document.querySelectorAll('.btn-group .btn');
            
            if (viewType === 'quizzes') {
                quizzesView.style.display = 'block';
                sectionsView.style.display = 'none';
                quizzesBtn.classList.replace('btn-secondary', 'btn-primary');
                sectionsBtn.classList.replace('btn-primary', 'btn-secondary');
            } else {
                quizzesView.style.display = 'none';
                sectionsView.style.display = 'block';
                quizzesBtn.classList.replace('btn-primary', 'btn-secondary');
                sectionsBtn.classList.replace('btn-secondary', 'btn-primary');
            }
        }

        // Toggle section content
        function toggleSection(sectionId) {
            const content = document.getElementById(sectionId);
            content.style.display = content.style.display === 'none' ? 'block' : 'none';
        }

        function toggleQuiz(quizId) {
            const content = document.getElementById(quizId);
            content.style.display = content.style.display === 'none' ? 'block' : 'none';
        }
        
        function confirmDelete(quizId, quizTitle) {
            if (confirm(`Are you sure you want to delete quiz "${quizTitle}" (ID: ${quizId})?\n\nThis will also delete all related questions and choices!`)) {
                fetch(`/delete_quiz/${quizId}`, { method: 'POST' })
                    .then(response => response.json())
                    .then(data => {
                        if (data.success) {
                            alert('Quiz deleted successfully!');
                            location.reload();
                        } else {
                            alert('Error: ' + data.error);
                        }
                    })
                    .catch(error => {
                        alert('Error: ' + error);
                    });
            }
        }
    </script>
</body>
</html>
'''

def get_quiz_data():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    
    try:
        # Get all quizzes with their sections
        cur.execute("""
            SELECT q.id, q.title, q.is_final, cs.title as section_title 
            FROM course_quiz q 
            LEFT JOIN course_coursesection cs ON q.section_id = cs.id 
            ORDER BY cs.order, q.id
        """)
        quizzes = [dict(row) for row in cur.fetchall()]
        
        # Get questions for each quiz
        for quiz in quizzes:
            cur.execute("""
                SELECT id, text 
                FROM course_question 
                WHERE quiz_id = %s 
                ORDER BY id
            """, (quiz['id'],))
            questions = [dict(row) for row in cur.fetchall()]
            
            # Get choices for each question
            for question in questions:
                cur.execute("""
                    SELECT text, is_correct 
                    FROM course_choice 
                    WHERE question_id = %s 
                    ORDER BY id
                """, (question['id'],))
                question['choices'] = [dict(row) for row in cur.fetchall()]
            
            quiz['questions'] = questions
            
        return quizzes
        
    finally:
        cur.close()
        conn.close()

@app.route('/')
def index():
    quizzes = get_quiz_data()
    sections = get_section_data()
    duplicate_groups = find_duplicate_quizzes(quizzes)
    return render_template_string(HTML_TEMPLATE, 
                                quizzes=quizzes, 
                                sections=sections,
                                duplicate_groups=duplicate_groups)

@app.route('/delete_quiz/<int:quiz_id>', methods=['POST'])
def delete_quiz(quiz_id):
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    try:
        # Start transaction
        cur.execute("BEGIN")
        
        # Delete choices for all questions in the quiz
        cur.execute("""
            DELETE FROM course_choice 
            WHERE question_id IN (
                SELECT id FROM course_question WHERE quiz_id = %s
            )
        """, (quiz_id,))
        
        # Delete questions
        cur.execute("DELETE FROM course_question WHERE quiz_id = %s", (quiz_id,))
        
        # Delete quiz
        cur.execute("DELETE FROM course_quiz WHERE id = %s", (quiz_id,))
        
        # Commit transaction
        cur.execute("COMMIT")
        
        return jsonify({'success': True})
    except Exception as e:
        cur.execute("ROLLBACK")
        return jsonify({'success': False, 'error': str(e)})
    finally:
        cur.close()
        conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8082)
