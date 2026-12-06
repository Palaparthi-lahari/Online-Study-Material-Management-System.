# Online Study Material Management System (StudyFlow Portal)

A centralized web-based digital academic repository developed as a Software Engineering final project.

---

## 🌟 Quick Start Options

### Option 1: Direct Browser Launch (Zero Setup Required)
You can directly open and run the complete web application without installing any dependencies:
1. Double-click **`index.html`** in this directory to open it in Chrome, Edge, Firefox, or any browser.
2. Or start the lightweight local server by running:
   ```bash
   py server.py
   # or
   python server.py
   ```
   and navigate to `http://127.0.0.1:8000` in your web browser.

---

## 🔐 Authentication & Login Interface

The portal includes a dedicated **Sign In & Student Registration Interface** matching the project's software requirements and test cases (**TC01, TC02, TC03**):

### Default Test Credentials:
| Stakeholder Role | Username / ID | Password | Access Capabilities |
| :--- | :--- | :--- | :--- |
| **Student** | `student` | `password123` | Search, filter, download notes, bookmark materials |
| **Faculty Member** | `faculty` | `password123` | Upload notes ($\le 25\text{ MB}$), manage uploads, broadcast announcements |
| **Subject Coordinator / HOD** | `coordinator` | `password123` | Audit 5-unit syllabus coverage across semester courses |
| **System Administrator** | `admin` | `password123` | Content moderation, user oversight, reset sample data |

> **Tip:** On the Sign In screen, you can click the **1-Click Quick Demo Login** buttons (`👨‍🎓 Student`, `👩‍🏫 Faculty`, `📋 Coordinator`, `🛡️ Admin`) to instantly log in without typing!

---

## 🚀 Key Features Implemented

### 1. Student Portal
* **Semester & Subject Filtering:** Browse lecture notes, PPTs, and question papers organized by Semester (1-8), Subject, and Unit (1-5).
* **Instant Keyword Search:** Real-time search by topic, unit name, title, or instructor.
* **Bookmarking Engine:** One-click save to "My Bookmarks" with persistent storage.
* **Direct File Download:** Real file generation and streaming with automatic download counter increments.
* **Course Announcements:** Live feed of exam dates, syllabus updates, and new material alerts.

### 2. Faculty Management Portal
* **Material Upload Modal:** Form with title, semester, subject, unit number (1-5), and file upload.
* **Upload Validations:** Enforces allowed formats (`.pdf`, `.ppt`, `.pptx`, `.doc`, `.docx`) and file size limits ($\le 25\text{ MB}$).
* **My Uploads Dashboard:** Track total downloads per document, replace outdated files, and manage uploaded resources.
* **Broadcast Announcements:** Send priority alerts (Normal, Important, Exam Alert) attached to specific subjects.

### 3. Administrator Control Panel
* **System Metrics:** Live counters for total materials, system downloads, registered accounts, and storage utilization.
* **Content Moderation:** Approve, review, or delete uploaded documents.
* **Data Management:** Restore default test data with one click.

### 4. Subject Coordinator & HOD View
* **Syllabus Unit Coverage Matrix:** Real-time audit across all 5 syllabus units per subject showing covered vs. missing topics.

---

## 🛠️ Technology Stack
* **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5.3, Bootstrap Icons
* **Local State Engine:** HTML5 `localStorage` API for stateful client operations
* **Backend Framework:** Python Django 4.2+ / 5.0 (Source code provided in `django_app/`)
* **Database:** Relational schema designed for MySQL 8.0 / SQLite

---

## 📁 Project Directory Structure
```
se final project/
├── index.html                      # Complete, interactive, standalone web application
├── server.py                       # Python HTTP server to preview the portal locally
├── README.md                       # Setup instructions and feature guide
├── SE_FINAL_PROJECT_Updated        # Complete Software Engineering project documentation
├── SE_FINAL_PROJECT_Updated.md     # Markdown copy of the complete project documentation
└── django_app/                     # Full Django MVC/MTV backend source code
    ├── manage.py
    ├── study_portal/
    │   ├── settings.py
    │   ├── urls.py
    │   └── wsgi.py
    └── materials/
        ├── models.py               # Database entities (User, Material, Unit, Subject, Bookmark, etc.)
        ├── views.py                # Controller business logic (Upload, Filter, Download, Bookmarks)
        ├── urls.py                 # Endpoint URL routes
        ├── forms.py                # Form definitions with 25MB validation
        └── admin.py                # Django admin site configuration with moderation actions
```
