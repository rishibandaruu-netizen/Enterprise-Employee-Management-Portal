<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0B1F4A,100:1E6FEB&height=230&section=header&text=Enterprise%20Employee%20Portal&fontSize=42&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Flask%20Employee%20Management%20System&descAlignY=62&descSize=22" alt="Enterprise Employee Management Portal" width="100%" />

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=22&duration=2600&pause=900&color=1E6FEB&center=true&vCenter=true&width=760&lines=Employees+%7C+Attendance+%7C+Leave;Payroll+%7C+Reports+%7C+Dashboard" alt="Portal modules" />

[![Python](https://img.shields.io/badge/Python-0B1F4A?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-1E6FEB?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/SQLite-0B1F4A?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-1E6FEB?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-0B1F4A?style=for-the-badge&logo=render&logoColor=white)](https://enterprise-employee-management-portal.onrender.com/)

</div>

---

## 🏢 Overview

A web-based Employee Management System developed using **Flask** and **SQLite**. The application helps organisations manage employee records, attendance, leaves, payroll and reports through an interactive dashboard.

> 🌐 **Live demo:** https://enterprise-employee-management-portal.onrender.com/

| Demo login | Value |
| --- | --- |
| **Username** | `admin` |
| **Password** | `admin123` |

---

## ✨ Features

| Module | Capabilities |
| --- | --- |
| 🔐 **Authentication** | Admin login authentication. |
| 👥 **Employees** | Employee CRUD operations — add, view, update and delete employees — plus employee search and profile view. |
| 📊 **Dashboard** | Dashboard statistics and department analysis. |
| 🗓️ **Attendance and leave** | Attendance tracking and leave management. |
| 💰 **Payroll** | Payroll management. |
| 📤 **Reports** | Export data to Excel and generate PDF reports. |
| 📱 **Interface** | Responsive Bootstrap UI. |

---

## 🏗️ How It Works

```mermaid
flowchart LR
    A[Admin browser] --> B[Flask application]
    B --> C[Jinja2 templates + Bootstrap]
    B --> D[(SQLite database)]
    B --> E[Excel export]
    B --> F[PDF reports]
```

---

## 🧰 Technologies Used

| Layer | Technology |
| --- | --- |
| **Backend** | Python, Flask |
| **Frontend** | HTML, CSS, Bootstrap, Jinja2 |
| **Database** | SQLite |
| **Reports** | openpyxl (Excel), ReportLab (PDF) |
| **Deployment** | Render, Gunicorn |

---

## 📁 Project Structure

```text
Enterprise-Employee-Management-Portal/
├── app.py             Flask application
├── config.py          Configuration
├── database.py        Database setup
├── templates/         Jinja2 templates (dashboard, employees, attendance,
│                      leave, payroll, reports and more)
├── static/            Static assets
├── Procfile           Deployment process definition
├── requirements.txt   Python dependencies
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/rishibandaruu-netizen/Enterprise-Employee-Management-Portal.git
cd Enterprise-Employee-Management-Portal
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
python app.py
```

### 4. Open the application

```text
http://127.0.0.1:5000
```

---

## 👨‍💻 Author

**Rishi Bandaru**

[![GitHub](https://img.shields.io/badge/GitHub-0B1F4A?style=flat-square&logo=github&logoColor=white)](https://github.com/rishibandaruu-netizen)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-1E6FEB?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/rishi-bandaru-9aa6862a5)

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:1E6FEB,100:0B1F4A&height=110&section=footer" alt="" width="100%" />

</div>
