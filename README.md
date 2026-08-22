# ExpenseTracker

ExpenseTracker is a Django-based personal finance management application for tracking income and expenses, managing daily transactions, and monitoring financial health through interactive reports and analytics.

## Features

- **User Authentication**: Secure registration, login, logout, and password management.
- **Financial Dashboard**: Real-time summary cards for Total Transactions, Total Income, Total Expense, and Current Balance.
- **Transaction Management**: Add, view, edit, and delete income and expense records with category tagging.
- **Interactive Reports**: Visual analytics for weekly, monthly (last 30 days), and yearly financial breakdowns with category charts.
- **Transaction History**: Search and filter past transactions by custom date ranges.
- **User Profile**: Manage personal information, monthly income, and savings targets.

## Tech Stack

- **Backend**: Python, Django 3.0.5
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript (ES6)
- **Data Visualization**: Chart.js
- **Icons & Typography**: FontAwesome 6, Inter font

## Environment Setup

A `.env.example` file is provided as a template. Set `DJANGO_SECRET_KEY` locally before running:

```powershell
$env:DJANGO_SECRET_KEY="your-secret-key-here"
```

> **Note:** Never commit your `.env` file or real secret keys to version control.

## Run Locally

### Prerequisites

- Python 3.8+ (Python 3.8 to 3.10 recommended for Django 3.0)
- Git

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ExpenseTracker
   ```

2. **Create and activate a virtual environment**
   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**
   ```bash
   python manage.py migrate
   ```

5. **Start the development server**
   ```bash
   python manage.py runserver
   ```

6. Open `http://127.0.0.1:8000/` in your browser.

## Project Structure

```text
ExpenseTracker/
├── ExpenseTracker/      # Project configuration and settings
├── home/                # Main application (models, views, URLs)
├── static/              # Static assets (CSS, JS, SVG illustrations)
├── templates/           # Django HTML templates
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
├── .gitignore           # Git ignore rules
└── README.md            # Project documentation
```

## Database

SQLite is used for local development. The database file (`db.sqlite3`) is excluded from version control via `.gitignore`.

## UI

Modern responsive fintech-inspired interface designed for seamless desktop and mobile use.

## Future Improvements

- Budget limit alerts and notifications
- CSV / Excel export for financial reports
- Multi-currency support
