# EventConnect - Alumni Event Registration System

A Python desktop GUI project. The complete frontend is built with **Tkinter/ttk** and the database is **SQLite3**.

## Requirements
- Python 3.10 or newer
- Tkinter (included with most Windows Python installations)
- No third-party packages are required.

## Run on Windows
1. Extract the ZIP file.
2. Open the `event_alumni_system` folder.
3. Open Command Prompt in this folder.
4. Run:

```bash
python main.py
```

The SQLite database is created automatically at `database/alumni.db`.

## Demo administrator
- Username: `admin`
- Password: `admin123`

Change this demo password before using the application with real information. The current demo build provides admin login and alumni account registration/login. A password-change screen for the administrator is a recommended next enhancement.

## Alumni account
Use **CREATE ALUMNI ACCOUNT** on the login screen. After registering, choose the Alumni role and sign in using the registered email and password.

## Main features
- Admin and alumni login
- Alumni self-registration
- Admin dashboard and alumni records
- Event creation, editing and deletion
- Alumni event registration with duplicate, deadline and capacity checks
- Attendance marking
- CSV reports

## Notes
- Dates must use `YYYY-MM-DD`, for example `2026-12-15`.
- This is a college demonstration project. Before real deployment, add stronger admin account management, audit logging, backups, and additional security review.
