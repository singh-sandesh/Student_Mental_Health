# Student Mental Health Platform

A Flask web application for student mental health support with AWS integrations.

## Quick Start

### Option 1: Run Locally (Development)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables (optional for testing):**
   ```bash
   # Windows PowerShell
   $env:AWS_REGION="us-east-1"
   $env:DYNAMODB_TABLE="student_appointments"
   $env:LAMBDA_FUNCTION_NAME="send-appointment-notification"
   $env:SES_EMAIL_FROM="noreply@example.com"
   $env:SES_EMAIL_TO="doctor@example.com"
   $env:AWS_ACCESS_KEY_ID="your-access-key"
   $env:AWS_SECRET_ACCESS_KEY="your-secret-key"

   # Linux/Mac
   export AWS_REGION="us-east-1"
   export DYNAMODB_TABLE="student_appointments"
   export LAMBDA_FUNCTION_NAME="send-appointment-notification"
   export SES_EMAIL_FROM="noreply@example.com"
   export SES_EMAIL_TO="doctor@example.com"
   export AWS_ACCESS_KEY_ID="your-access-key"
   export AWS_SECRET_ACCESS_KEY="your-secret-key"
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Access the app:**
   Open your browser and go to: `http://localhost:5000`

### Option 2: Run with Docker

1. **Build the Docker image:**
   ```bash
   docker build -t mental-health-app .
   ```

2. **Run the container:**
   ```bash
   docker run -p 5000:5000 \
     -e AWS_REGION="us-east-1" \
     -e DYNAMODB_TABLE="student_appointments" \
     -e LAMBDA_FUNCTION_NAME="send-appointment-notification" \
     -e SES_EMAIL_FROM="noreply@example.com" \
     -e SES_EMAIL_TO="doctor@example.com" \
     -e AWS_ACCESS_KEY_ID="your-access-key" \
     -e AWS_SECRET_ACCESS_KEY="your-secret-key" \
     mental-health-app
   ```

3. **Access the app:**
   Open your browser and go to: `http://localhost:5000`

### Option 3: Run with Gunicorn (Production)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run with gunicorn:**
   ```bash
   gunicorn app:app --bind 0.0.0.0:5000
   ```

## Features

- **Mental Health Materials**: Browse recommended books, articles, and PDFs
- **Chatbot**: Interactive chat interface with mock responses
- **Book Appointment**: Schedule counseling sessions (saves to DynamoDB, triggers Lambda, sends email via SES)
- **Join Discord**: Link to Discord community

## AWS Setup

Before using AWS features, ensure:

1. **DynamoDB Table**: Create a table named `student_appointments` with:
   - Partition key: `id` (String)
   - Attributes: `name`, `email`, `date`, `message`, `created_at`

2. **Lambda Function**: Create a Lambda function named `send-appointment-notification` (or update the function name in environment variables)

3. **SES**: Verify your email addresses in Amazon SES:
   - From email: `noreply@example.com`
   - To email: `doctor@example.com`

4. **IAM Permissions**: Ensure your AWS credentials have permissions for:
   - DynamoDB: `PutItem` on the table
   - Lambda: `InvokeFunction`
   - SES: `SendEmail`

## Development Notes

- The app uses mock responses for the chatbot
- AWS integrations will fail gracefully if credentials are not configured
- For local testing without AWS, the app will still run but AWS operations will fail

