"""
AWS boto3 utility functions for DynamoDB, Lambda, and SES
Handles booking data storage, Lambda triggers, and email notifications
"""

import boto3
import os
import json
from botocore.exceptions import ClientError

# AWS Configuration - use environment variables for credentials
AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')
DYNAMODB_TABLE = os.environ.get('DYNAMODB_TABLE', 'student_appointments')
LAMBDA_FUNCTION_NAME = os.environ.get('LAMBDA_FUNCTION_NAME', 'send-appointment-notification')
SES_EMAIL_FROM = os.environ.get('SES_EMAIL_FROM', 'noreply@example.com')
SES_EMAIL_TO = os.environ.get('SES_EMAIL_TO', 'doctor@example.com')

# Initialize AWS clients
# Note: In production, use IAM roles or environment variables for credentials
# AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY should be set as environment variables
dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)
lambda_client = boto3.client('lambda', region_name=AWS_REGION)
ses_client = boto3.client('ses', region_name=AWS_REGION)

def save_booking_to_dynamodb(data):
    """
    Save booking data to DynamoDB table
    
    Args:
        data (dict): Booking data containing id, name, email, date, message, created_at
    
    Returns:
        dict: Response from DynamoDB put_item operation
    """
    try:
        table = dynamodb.Table(DYNAMODB_TABLE)
        
        # Prepare item for DynamoDB
        item = {
            'id': data['id'],
            'name': data['name'],
            'email': data['email'],
            'date': data['date'],
            'message': data.get('message', ''),
            'created_at': data.get('created_at', '')
        }
        
        # Save to DynamoDB
        response = table.put_item(Item=item)
        print(f"Successfully saved booking {data['id']} to DynamoDB")
        return response
    except ClientError as e:
        print(f"Error saving to DynamoDB: {e}")
        raise
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise

def trigger_lambda(booking_id):
    """
    Trigger Lambda function to process appointment notification
    
    Args:
        booking_id (str): Unique booking identifier
    
    Returns:
        dict: Response from Lambda invoke operation
    """
    try:
        # Prepare payload for Lambda function
        payload = {
            'booking_id': booking_id,
            'action': 'send_notification'
        }
        
        # Invoke Lambda function
        response = lambda_client.invoke(
            FunctionName=LAMBDA_FUNCTION_NAME,
            InvocationType='Event',  # Asynchronous invocation
            Payload=json.dumps(payload)
        )
        
        print(f"Successfully triggered Lambda function for booking {booking_id}")
        return response
    except ClientError as e:
        print(f"Error invoking Lambda: {e}")
        # Don't raise - Lambda trigger failure shouldn't block booking
        return None
    except Exception as e:
        print(f"Unexpected error invoking Lambda: {e}")
        return None

def send_email_via_ses(booking_data):
    """
    Send email notification via Amazon SES to counselor/doctor
    
    Args:
        booking_data (dict): Booking data containing appointment details
    
    Returns:
        dict: Response from SES send_email operation
    """
    try:
        # Prepare email content
        subject = f"New Appointment Booking - {booking_data['name']}"
        
        # Format email body
        body_text = f"""
New Student Appointment Booking

Student Name: {booking_data['name']}
Email: {booking_data['email']}
Appointment Date/Time: {booking_data['date']}
Message: {booking_data.get('message', 'No message provided')}

Booking ID: {booking_data['id']}
Created At: {booking_data.get('created_at', 'N/A')}
"""
        
        body_html = f"""
<html>
<head></head>
<body>
    <h2>New Student Appointment Booking</h2>
    <p><strong>Student Name:</strong> {booking_data['name']}</p>
    <p><strong>Email:</strong> {booking_data['email']}</p>
    <p><strong>Appointment Date/Time:</strong> {booking_data['date']}</p>
    <p><strong>Message:</strong> {booking_data.get('message', 'No message provided')}</p>
    <hr>
    <p><small>Booking ID: {booking_data['id']}</small></p>
    <p><small>Created At: {booking_data.get('created_at', 'N/A')}</small></p>
</body>
</html>
"""
        
        # Send email via SES
        response = ses_client.send_email(
            Source=SES_EMAIL_FROM,
            Destination={
                'ToAddresses': [SES_EMAIL_TO]
            },
            Message={
                'Subject': {
                    'Data': subject,
                    'Charset': 'UTF-8'
                },
                'Body': {
                    'Text': {
                        'Data': body_text,
                        'Charset': 'UTF-8'
                    },
                    'Html': {
                        'Data': body_html,
                        'Charset': 'UTF-8'
                    }
                }
            }
        )
        
        print(f"Successfully sent email notification for booking {booking_data['id']}")
        return response
    except ClientError as e:
        print(f"Error sending email via SES: {e}")
        # Don't raise - email failure shouldn't block booking
        return None
    except Exception as e:
        print(f"Unexpected error sending email: {e}")
        return None

