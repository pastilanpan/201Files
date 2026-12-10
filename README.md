# Digital Employee Records System (201Files)

A digital employee records management system designed to help organizations store, organize, manage, and maintain employee 201 files in one centralized application.

The system aims to simplify traditional paper-based employee record management by providing a more organized, accessible, and secure digital alternative.

## Overview

The **Digital Employee Records System** is a Django-based application developed to manage employee information and their corresponding employment documents.

It provides an administrative interface for managing employee records, organizing employees by unit or department, and uploading and maintaining digital copies of employee documents.

The project is also being developed toward an offline Windows desktop application, allowing organizations to manage employee records without depending on a continuous internet connection.

## Features

- **Employee Management** – Create, view, update, and manage employee profiles.
- **Unit Management** – Organize employees according to their assigned units or departments.
- **Document Management** – Upload, store, and manage employee documents digitally.
- **Multiple Document Upload** – Support for uploading multiple files for employee records.
- **Data Encryption** – Protect selected sensitive employee information through field-level encryption.
- **Administrative Dashboard** – Manage employee records through a customized administration interface.
- **Database Backup** – Generate downloadable backups of system data.
- **Offline Desktop Development** – Development toward a standalone Windows application.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web application framework |
| SQLite | Database management |
| HTML5 | Page structure |
| CSS3 | Styling |
| JavaScript | Frontend functionality |
| Bootstrap 5 | Responsive user interface |
| PyInstaller | Windows executable packaging |
| pywebview | Desktop application interface |

## Project Structure

```text
Digital-Employee-Records-System/
│
├── manage.py
├── requirements.txt
├── db.sqlite3
│
├── employees/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── templates/
├── static/
├── media/
│
└── config/
    ├── settings.py
    ├── urls.py
    └── ...
```

*Note: The structure above is an illustrative example. Adjust it to match the actual repository.*

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
```

### 2. Navigate to the Project Directory

```bash
cd YOUR-REPOSITORY
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root and configure the required environment variables.

```env
SECRET_KEY=your-secret-key
DEBUG=True
FIELD_ENCRYPTION_KEY=your-encryption-key
```

Use your own securely generated keys. Never publish actual secret or encryption keys.

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Create an Administrator Account

```bash
python manage.py createsuperuser
```

### 8. Run the Development Server

```bash
python manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

## Security Considerations

This project handles employee records, which may contain confidential and personally identifiable information.

- Never commit actual employee records or personal documents.
- Keep `.env` files and encryption keys private.
- Do not expose production database files.
- Configure appropriate access controls before deployment.
- Use HTTPS when deploying the application online.
- Maintain secure and regular database backups.

**Important:** Losing the encryption key may make previously encrypted information unreadable. Keep secure backups of the necessary keys separately from the database.

## Project Status

<PRIVATE_STATUS>

This project is under development. Features, improvements, and desktop application packaging are subject to changes.

## Future Improvements

- Enhanced user and role management.
- Improved employee document categorization.
- Advanced search and filtering.
- Employee record reporting.
- Improved backup and recovery functionality.
- Application activation and license management.
- Standalone Windows desktop distribution.

## License

No license has been assigned yet.

Until a license is added, all rights are reserved by the project owner. Please contact the owner for permission before redistributing or modifying this project.

---

**Digital Employee Records System (201Files)**

*Making employee record management more organized, accessible, and efficient.*
