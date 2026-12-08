# CloudVault: Cloud-Based Personal Data Leak Detector

A Streamlit app that scans TXT, PDF and DOCX files for personal data, masks what it finds and keeps a private scan history in Supabase. Every user signs in with a non-identifying username and sees only their own records.

## Features

- Registration and login before any page is reachable
- Username and password only. No email address or phone number is requested
- Passwords hashed with salted Argon2id and never stored in plain text
- Account lockout for 15 minutes after 5 failed sign-ins
- Sessions expire after 8 hours and can be ended with the Logout button
- Dashboard, Scan Document and Cloud History pages, all filtered by the signed-in user ID
- Detector for emails, Aadhaar-like numbers, phone numbers, credit-card-like numbers and IP addresses, with masking and risk levels

## What is stored in the cloud

The scan_reports table holds only: user ID, file type (txt, pdf, docx or unknown), total findings, risk level, detected category names and scan date.

It never holds original filenames, document text, masked previews or detected values. The app_users table holds the username, the password hash and lockout counters.

## Setup

1. Create a Supabase project.
2. In the Supabase SQL Editor, run one of these:
   - New project: run schema.sql
   - Existing scan_reports table: run migration.sql
3. Copy .env.example to .env and fill in your values:

       SUPABASE_URL=https://your-project-ref.supabase.co
       SUPABASE_SECRET_KEY=your-secret-key

4. Install the packages and start the app (see the PowerShell commands below).

## Migration notes

migration.sql does the following in one transaction:

- Creates app_users
- Adds user_id and file_type to scan_reports
- Deletes old rows that have no owner, because they cannot be assigned to any user
- Drops the file_name and masked_preview columns
- Enables row level security on both tables and removes access for the public anon and authenticated roles
- Lists the final scan_reports columns so you can confirm nothing sensitive remains

Export your old data first if you need it. The migration cannot be undone.

## Run on Windows (PowerShell)

    cd "C:\path\to\Cloud-Based-Personal-Data-Leak-Detector"
    python -m venv venv
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    streamlit run app.py

Skip the python -m venv line if the venv folder already exists.

## Security notes

- The Supabase secret key is read from .env on the server side only. It is never rendered in the interface, never sent to the browser and must never be committed. .env is listed in .gitignore.
- The app talks to Supabase with the secret key, which bypasses row level security, so every query filters by the user ID taken from the server-side session and never from user input.
- Login errors are generic and do not reveal whether a username exists.
- Streamlit sessions live in server memory, so refreshing the browser tab signs the user out.
- Passwords cannot be recovered because no email is collected. A forgotten password means creating a new account.

## Project files

- app.py: interface, dashboard, scanning and history
- auth.py: registration, login, hashing, lockout and the login page
- detector.py: pattern detection, masking and risk level
- file_reader.py: TXT, PDF and DOCX text extraction
- supabase_client.py: Supabase connection
- schema.sql: full schema for a new project
- migration.sql: upgrade for an existing project
- test_detector.py and test_connection.py: quick manual checks
