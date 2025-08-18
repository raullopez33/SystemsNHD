# 🏗️ Home Development — SQLite Dashboard  

A lightweight **construction management dashboard** built with [Streamlit](https://streamlit.io/) and [SQLite](https://www.sqlite.org/).  
It provides an **all-in-one tool** for tracking **projects, employees, payroll, business costs, and analytics** — without needing a big external database or server.  

---

## ✨ Features  
- **Projects**: Add, edit, delete, and track cost, revenue, deadlines, and status.  
- **Employees**: Manage employee records and hourly rates.  
- **Time Entries**: Log work hours per employee.  
- **Business Costs**: Record expenses with validation.  
- **Analytics**:  
  - Project profitability (revenue vs cost).  
  - Weekly payroll summary by employee.  
- **Local Persistence**: Data stored in a single SQLite file (`nhd_dashboard.db`).  
- **Backup**: Download and share the database file.  

---

## 🚀 Quick Start  

### 1. Clone or Download  
```bash
git clone https://github.com/<your-org>/<repo>.git
cd <repo>
```

### 2. Install Requirements  
Python 3.9+ recommended.  
```bash
pip install streamlit pandas pytz
```

### 3. Run the Dashboard  
```bash
streamlit run dashboard_sqlite.py
```

The app will open in your browser at `http://localhost:8501`.  

---

## 📂 Database  
- The SQLite database file is **created automatically** as `nhd_dashboard.db`.  
- To back up your data, copy or download this file from within the app.  
- You can also open it with tools like [DB Browser for SQLite](https://sqlitebrowser.org/).  

---

## 🔒 Security Notes  
- This dashboard is designed for **local or internal use**.  
- If you want to deploy it on the internet:  
  - Add **authentication** (e.g., [streamlit-authenticator](https://github.com/mkhorasani/streamlit-authenticator)).  
  - Run behind a **VPN** or private network.  
  - Use a stronger database (e.g., PostgreSQL) if multiple users access it.  

---

## 📊 Example Screenshots  

- **Projects Management**  
  ![Projects tab screenshot](/Users/raullopez/Documents/SystemsNHD/Project-example.png)  

- **Weekly Payroll Summary**  
  ![Payroll analytics screenshot](/Users/raullopez/Documents/SystemsNHD/payroll_example.png)  

---

## 🛠️ Tech Stack  
- **Frontend**: Streamlit  
- **Database**: SQLite  
- **Language**: Python 3  

---

## 🤝 Contributing  
1. Fork this repo  
2. Create a feature branch (`git checkout -b feature/new-idea`)  
3. Commit your changes (`git commit -m 'Add new idea'`)  
4. Push to your branch (`git push origin feature/new-idea`)  
5. Create a Pull Request  
