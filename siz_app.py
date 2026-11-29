##### FINAL - Part 3 #####
##### CSEC-380/480 - Vladislav Siz ####

'''
3) Part 2 registration app, extended to save valid registrations to Postgres.
'''

from flask import Flask, render_template, request, redirect, url_for
import re
import logging
import psycopg2


# Instantiate Flask app and setup logging
app = Flask(__name__)
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[logging.FileHandler('web_log.log'), logging.StreamHandler()]
)
# Keep the debug reloader's file-watcher noise out of the log
logging.getLogger('watchdog').setLevel(logging.WARNING)

# Database settings (hardcoded, matching vars.yml)
DB_HOST = '127.0.0.1'
DB_PORT = 5432
DB_NAME = 'flask_db'
DB_USER = 'vsiz'
DB_PASSWORD = 'csec380480'


def save_user(firstname, lastname, phone, email, department):
    """Insert a validated registration into the users table."""
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
                            user=DB_USER, password=DB_PASSWORD)
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO users (first_name, last_name, phone_number, email_address, department) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (firstname, lastname, phone, email, department)
                )
        logging.info(f'User saved to database | Email: {email}')
    finally:
        conn.close()


# Add Flask route that targets the root directory
@app.route('/')
def index():
    fields = {
        'first_name': {
            'name': 'firstname',
            'description': 'First Name:',
            'placeholder': 'Enter your first name'
        },
        'last_name': {
            'name': 'lastname',
            'description': 'Last Name:',
            'placeholder': 'Enter your last name'
        },
        'phone': {
            'name': 'phone',
            'description': 'Phone Number:',
            'placeholder': 'Enter your phone number'
        },
        'email': {
            'name': 'email',
            'description': 'Email Address:',
            'placeholder': 'Enter your email address'
        },
    }

    departments = [
        {'id': 'HR', 'name': 'Human Resources'},
        {'id': 'IT', 'name': 'Information Technology'},
        {'id': 'Finance', 'name': 'Finance'},
        {'id': 'Marketing', 'name': 'Marketing'},
        {'id': 'Sales', 'name': 'Sales'}
    ]

    # Logging debug message that states the template is being rendered
    logging.debug('Rendering Template...')

    # Render Jinja template
    return render_template('register.j2', fields=fields, departments=departments)


# Add Flask route that lets user post form data
@app.route('/register', methods=['POST'])
def register():
    # Get form data
    firstname = request.form.get('firstname', '').strip()
    lastname = request.form.get('lastname', '').strip()
    phone = request.form.get('phone', '').strip()
    email = request.form.get('email', '').strip()
    department = request.form.get('department', '').strip()

    # Logging debug message that displays the collected form data
    logging.debug(f'Form Data | First Name: {firstname}, Last Name: {lastname}, '
                  f'Phone: {phone}, Email: {email}, Department: {department}')

    # Define email regex
    email_regex = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$'

    # Validate Email. If validation fails, call the error function and include an error message.
    # Logging error message that states the incorrect email.
    if not re.match(email_regex, email):
        logging.error(f'Email Regex did not match. Email Given: {email}')
        return redirect(url_for('error', message='Invalid email format. Please enter a valid email (e.g., user@domain.com).'))

    # Define phone regex (10 digits, optional parentheses, dashes, dots or spaces, e.g. 312-555-0231)
    phone_regex = r'^\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}$'

    # Validate Phone. If validation fails, call the error function and include an error message.
    # Logging error message that states the incorrect phone number.
    if not re.match(phone_regex, phone):
        logging.error(f'Phone Regex did not match. Phone Given: {phone}')
        return redirect(url_for('error', message='Invalid phone number. Please enter a valid phone number.'))

    # If all inputs are valid, redirect to root/index
    # Save the user to the database, then log success
    save_user(firstname, lastname, phone, email, department)
    logging.info(f'User Registered! | First Name: {firstname}, Last Name: {lastname}, '
                 f'Phone: {phone}, Email: {email}, Department: {department}')
    return redirect(url_for('index'))


# Add a Flask route that displays an error if incorrect format is submitted
@app.route('/error')
def error():
    # Get error message from URL parameter
    message = request.args.get('message', 'An unknown error occurred.')
    # Logging info message stating the error template has been rendered
    logging.info('Error template rendered')
    # Render error HTML code that displays error message from parameter
    return render_template('error.j2', message=message)


if __name__ == '__main__':
    # Logging info message that states the webserver is running
    logging.info('Starting Flask webserver on port 5000')
    # Run webserver (0.0.0.0 so it is reachable from outside the container)
    app.run(host='0.0.0.0', port=5000)
