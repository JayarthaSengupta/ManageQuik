# ManageQuik — Management & Performance Tracking System

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.x-4479A1?logo=mysql&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.x-11557C?logo=python&logoColor=white)
![python--dotenv](https://img.shields.io/badge/python--dotenv-1.x-ECD53F?logo=dotenv&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-blue.svg)

# ManageQuik — Team & Performance Management Platform

ManageQuik is a Flask-based web application designed to simplify team management and performance tracking.

Originally developed around an esports organization, it brings member information, role-based access and game performance records into one centralized workspace.

Managers can oversee members and access all game datasets, while In-Game Leaders (IGLs) can maintain their assigned team's performance records and Gamers can review their statistics.

## Features

### Role-Based Access

ManageQuik supports three user designations:

| Role | Permissions |
|---|---|
| Manager | Access all game datasets, view the member database and register new members. |
| IGL | View and update performance records for their assigned game. |
| Gamer | View performance records for their assigned game. |

Users are automatically directed to the appropriate workspace based on their designation.

### Performance Dashboard

- Separate performance datasets for Valorant, CS:GO and BGMI.
- Summary statistics for recorded games and rounds.
- Interactive line charts comparing rounds won and lost.
- Tabular access to historical performance records.
- Forms for adding new performance entries.

### Member Management

- Centralized MySQL-backed member database.
- View registered member information.
- Register new members through the web interface.
- Assign designations and games to members.
- Validate usernames and six-digit user IDs.

### Data Management

- Persistent performance records stored in CSV files.
- Pandas-based data processing.
- Automatic validation of required CSV columns.
- Configurable database credentials and data-directory settings.
- Database transaction handling and connection cleanup.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and backend processing |
| Flask | Web application and routing |
| MySQL | Member information storage |
| MySQL Connector/Python | Database connectivity |
| Pandas | Performance data processing |
| CSV | Performance record storage |
| HTML, CSS, JavaScript | Frontend interface |
| Jinja2 | Dynamic HTML rendering through Flask templates |
| Chart.js | Interactive performance charts |
| python-dotenv | Environment-based configuration |

## Application Architecture

ManageQuik uses a Flask-based server-rendered architecture.

The Flask backend handles authentication, session management, role-based authorization and application routes. MySQL stores member information, while Pandas processes performance records stored in separate CSV datasets.

The frontend uses Jinja2 templates, HTML, CSS and JavaScript to render dashboards, tables, forms and interactive charts.

### Application Workflow

1. A user signs in using their registered username and six-digit user ID.
2. The application retrieves their member information from MySQL.
3. Their designation determines which pages and operations they can access.
4. Performance data is loaded from the corresponding game-specific CSV file.
5. Pandas processes the records before they are displayed.
6. Authorized users can submit new performance records, which are saved back to the corresponding CSV file.

## Project Structure

```text
ManageQuik/
│
├── web_app.py
├── database.py
├── game_data.py
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── game.html
│   └── members.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       ├── app.js
│       └── chart.js
│
├── data/
│   ├── ValorantData.csv
│   ├── CSGOData.csv
│   └── BGMIData.csv
│
├── requirements-web.txt
├── env.example
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd ManageQuik
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements-web.txt
```

### 4. Configure MySQL

Create the database:

```sql
CREATE DATABASE outset;

USE outset;

CREATE TABLE emp (
    name VARCHAR(100),
    designation VARCHAR(20),
    dob DATE,
    username VARCHAR(50) UNIQUE,
    user_id INT UNIQUE,
    game_name VARCHAR(50)
);
```

The `emp` table stores member information, including their designation, login credentials and assigned game.

### 5. Configure Environment Variables

Copy `env.example` to `.env` and update the database credentials.

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=outset

FLASK_SECRET_KEY=your_long_random_secret

GAME_DATA_DIR=data
```

Generate a secure random Flask secret key rather than using the development fallback.

### 6. Run the Application

Ensure MySQL is running and the three CSV datasets are available in the configured data directory.

Start the application:

```bash
python web_app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Data Storage

ManageQuik uses two storage mechanisms:

**MySQL — Member Information**

Stores member profiles, designations, usernames, user IDs and assigned games.

**CSV — Performance Records**

Each game maintains an independent dataset containing:

- Date
- Games Won
- Games Lost
- Rounds Won
- Rounds Lost

Performance updates are written back to their respective CSV files.

## Security Considerations

The application implements:

- Session-based authentication.
- Role-based route authorization.
- CSRF token validation for POST requests.
- Parameterized SQL insertion.
- Server-side input validation.
- Environment-based database configuration.

The current login mechanism uses a username and six-digit user ID rather than password-based authentication. It should not be treated as production-grade authentication.

The development configuration also needs hardening before public deployment, including a securely configured secret key, disabled debug mode and appropriate session-cookie settings.

## Current Limitations

- Performance records are stored in CSV files rather than a centralized database.
- The application does not implement password-based authentication.
- Member management currently supports viewing and adding records, not editing or deleting them.
- Automated unit and integration tests are not included.
- Concurrent CSV updates are not protected by a dedicated locking mechanism.
- The application has not been verified as production-deployed.

## Future Improvements

- Password-based authentication and stronger account security.
- Centralized performance data storage.
- More detailed analytics and performance comparisons.
- Member editing and deletion functionality.
- Automated testing.
- Improved deployment configuration and production hardening.

---

**ManageQuik** brings team administration and performance tracking together in a single web workspace, making organizational data easier to maintain, access and review.
