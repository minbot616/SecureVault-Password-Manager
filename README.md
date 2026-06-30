# SecureVault – Password Manager

SecureVault is a local desktop password manager built using Python and CustomTkinter for a clean, modern dark interface. All credential records are stored in a local SQLite database and encrypted using AES-128-CBC via the Fernet wrapper from Python's `cryptography` library. Decryption keys are derived on login using PBKDF2HMAC with 100,000 iterations and a local salt.

## Key Features

- **Local Encryption**: Zero-knowledge storage. Raw master passwords are never stored. Verification uses an encrypted token checks.
- **Credential Storage**: Store, search, edit, and delete passwords along with website domains, usernames/emails, notes, and category filters.
- **Sleek CustomTkinter UI**: Fully responsive sidebar layout with cards, categorized list rows, quick copy buttons, show/hide password buttons, and dynamic tooltips.
- **Secure Generator**: Customizable password generator (8-32 characters, configurable charsets) with a real-time strength meter.
- **Security Safeguards**: 15-second lockout cooldown after 3 failed login attempts. In-memory keys are cleared immediately on logout or window closure.
- **Vault Migration Tools**: Import and export credentials via CSV files (includes validation checks and duplicate alerts).
- **Master Password Change**: Rotates the master key by decrypting all stored credentials and re-encrypting them under the new key inside a single transaction.

## Screenshots

### Login

![Login](screenshots/login.png)

### Dashboard

![Dashboard](screenshots/dashboard.png)

### Add Password

![Add Password](screenshots/add-password.png)

### Password Generator

![Password Generator](screenshots/generator.png)

### Settings

![Settings](screenshots/settings.png)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/minbot616/SecureVault-Password-Manager.git
   cd SecureVault-Password-Manager
   ```

2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the app:
   ```bash
   python app.py
   ```

## Development and Architecture

The codebase is organized into modular Python files:
- `app.py`: Entry point and window view coordinator.
- `database.py`: Core SQLite wrappers and CRUD queries.
- `auth.py`: State controller for login, signup, and re-key transactions.
- `encryption.py`: PBKDF2 salt derivation and Fernet encryption/decryption.
- `password_generator.py`: Secure secret choices and strength scoring.
- `ui/`: Subdirectories containing CustomTkinter frames, modal dialog layouts, settings controls, and widgets.