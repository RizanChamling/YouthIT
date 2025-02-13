function initQuiz() {
    const quizForm = document.getElementById('quiz-form');
    if (!quizForm) return;

    // Highlight selected choice
    const choiceItems = document.querySelectorAll('.choice-item');
    choiceItems.forEach(item => {
        item.addEventListener('click', function() {
            const radio = this.querySelector('input[type="radio"]');
            radio.checked = true;
            
            // Remove selected class from siblings
            const siblings = this.parentElement.querySelectorAll('.choice-item');
            siblings.forEach(sibling => sibling.classList.remove('selected'));
            
            // Add selected class to clicked item
            this.classList.add('selected');
        });
    });

    // Form validation
    quizForm.addEventListener('submit', function(e) {
        const questions = document.querySelectorAll('.question-card');
        let allAnswered = true;
        
        questions.forEach(question => {
            const choices = question.querySelectorAll('input[type="radio"]');
            const answered = Array.from(choices).some(choice => choice.checked);
            
            if (!answered) {
                allAnswered = false;
                question.scrollIntoView({ behavior: 'smooth' });
                question.style.border = '2px solid red';
            } else {
                question.style.border = 'none';
            }
        });
        
        if (!allAnswered) {
            e.preventDefault();
            alert('Please answer all questions before submitting.');
        }
    });
}

// Initialize quiz when DOM is ready
/*
document.addEventListener('DOMContentLoaded', initQuiz);
*/
