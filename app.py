"""
Flask application for Student Mental Health Platform
Main entry point with routes for all pages
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import os
from datetime import datetime
import uuid
from boto3_utils import save_booking_to_dynamodb, trigger_lambda, send_email_via_ses

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Sample data for Mental Health Materials page
SAMPLE_MATERIALS = [
    {
        'title': 'The Body Keeps the Score',
        'author': 'Bessel van der Kolk',
        'type': 'Book',
        'description': 'A groundbreaking book on trauma and recovery.',
        'link': '#'
    },
    {
        'title': 'Feeling Good: The New Mood Therapy',
        'author': 'David D. Burns',
        'type': 'Book',
        'description': 'Cognitive behavioral therapy techniques for depression.',
        'link': '#'
    },
    {
        'title': 'Understanding Anxiety Disorders',
        'author': 'Mental Health Foundation',
        'type': 'Article',
        'description': 'Comprehensive guide to understanding and managing anxiety.',
        'link': '#'
    },
    {
        'title': 'Mindfulness-Based Stress Reduction Guide',
        'author': 'Dr. Jon Kabat-Zinn',
        'type': 'PDF',
        'description': 'A practical guide to mindfulness practices.',
        'link': '#'
    },
    {
        'title': 'Cognitive Behavioral Therapy Workbook',
        'author': 'Various Authors',
        'type': 'PDF',
        'description': 'Self-help workbook with CBT exercises.',
        'link': '#'
    }
]

# Sample responses for chatbot
CHATBOT_RESPONSES = [
    "I understand you're going through a difficult time. Remember, it's okay to ask for help.",
    "Many students experience stress and anxiety. You're not alone in this.",
    "Have you considered speaking with a counselor? They can provide professional support.",
    "Taking care of your mental health is important. What specific area would you like to discuss?",
    "It's great that you're reaching out. Self-awareness is the first step toward wellness.",
    "Remember to practice self-care: get enough sleep, eat well, and take breaks when needed."
]

@app.route('/')
def index():
    """Dashboard page - main landing page with 4 large buttons"""
    return render_template('dashboard.html')

@app.route('/materials')
def materials():
    """Mental Health Materials page - displays recommended books, articles, and PDFs"""
    return render_template('materials.html', materials=SAMPLE_MATERIALS)

@app.route('/chatbot')
def chatbot():
    """Chatbot page - simple chat interface with mock responses"""
    return render_template('chatbot.html')

@app.route('/chatbot/send', methods=['POST'])
def chatbot_send():
    """Handle chatbot message submission"""
    data = request.get_json()
    user_message = data.get('message', '')
    
    # Simple mock response - in production, integrate with actual chatbot API
    import random
    response = random.choice(CHATBOT_RESPONSES)
    
    return jsonify({
        'response': response,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })

@app.route('/book', methods=['GET', 'POST'])
def book():
    """Book Appointment page - form to book counseling session"""
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        message = request.form.get('message', '').strip()
        appointment_date = request.form.get('date', '').strip()
        appointment_time = request.form.get('time', '').strip()
        
        # Validate required fields
        if not all([name, email, appointment_date, appointment_time]):
            flash('Please fill in all required fields.', 'error')
            return render_template('book.html')
        
        # Combine date and time
        datetime_str = f"{appointment_date} {appointment_time}"
        
        # Prepare booking data
        booking_data = {
            'id': str(uuid.uuid4()),
            'name': name,
            'email': email,
            'date': datetime_str,
            'message': message,
            'created_at': datetime.now().isoformat()
        }
        
        try:
            # Save to DynamoDB
            save_booking_to_dynamodb(booking_data)
            
            # Trigger Lambda function
            trigger_lambda(booking_data['id'])
            
            # Send email via SES
            send_email_via_ses(booking_data)
            
            flash('Appointment booked successfully! You will receive a confirmation email shortly.', 'success')
            return redirect(url_for('book'))
        except Exception as e:
            flash(f'Error booking appointment: {str(e)}', 'error')
            return render_template('book.html')
    
    return render_template('book.html')

@app.route('/discord')
def discord():
    """Join Discord page - redirects to Discord invite"""
    # In production, replace with actual Discord invite link
    discord_invite = os.environ.get('DISCORD_INVITE', 'https://discord.gg/example')
    return redirect(discord_invite)

if __name__ == '__main__':
    # For development only
    app.run(debug=True, host='0.0.0.0', port=5000)

