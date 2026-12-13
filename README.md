# 💰 SpendSmart AI

### AI-Powered Personal Finance Management System

SpendSmart AI is a Machine Learning-powered personal finance management application designed to help users track expenses, manage budgets, analyze spending patterns and estimate future monthly expenses.

The application combines Natural Language Processing, Machine Learning, interactive data visualization and database management in a single platform.
## 🚀 Live Demo

[Launch SpendSmart AI](https://spendsmart-ai-njpo2ts6vyad2k72cpcgrx.streamlit.app/)

[View Source Code](https://github.com/sreekar9797/SpendSmart-AI)

Note: This application is intended for demonstration purposes. Please use sample financial data.

## 🚀 Features

- Daily expense tracking
- Automatic expense category prediction
- Add, edit, delete and search transactions
- SQLite database integration
- Monthly income and budget management
- Budget utilization alerts
- Future expense forecasting
- Interactive financial analytics dashboard
- Month and year filters
- Category-wise expense visualization
- CSV, Excel and PDF report generation
- Professional dark-themed interface

## 🤖 Machine Learning Models

| Model | Algorithm | Purpose |
|---|---|---|
| Expense Classifier | Multinomial Naive Bayes | Predict expense categories |
| Expense Forecast | Linear Regression | Estimate future monthly expenses |

The classification model uses TF-IDF vectorization to convert expense descriptions into numerical features.

The forecasting model learns historical monthly spending trends and generates estimates for the following one to six months.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Web application |
| SQLite | Database management |
| Pandas | Data processing |
| Scikit-learn | Machine Learning |
| Joblib | Model serialization |
| Plotly | Interactive visualization |
| OpenPyXL | Excel reports |
| ReportLab | PDF reports |

## 📁 Project Structure

```text
SpendSmart-AI/
├── .streamlit/
│   └── config.toml
├── components/
│   ├── dashboard.py
│   └── reports.py
├── data/
│   ├── expenses.csv
│   └── monthly_expenses.csv
├── database/
│   └── db.py
├── models/
│   ├── train_model.py
│   ├── test_model.py
│   ├── predict.py
│   ├── train_forecast.py
│   ├── forecast.py
│   ├── expense_classifier.pkl
│   └── expense_forecast.pkl
├── .gitignore
├── requirements.txt
├── README.md
└── app.py
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/SpendSmart-AI.git
cd SpendSmart-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Install dependencies on Windows

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Train the Machine Learning models if required

```powershell
.\venv\Scripts\python.exe models\train_model.py
.\venv\Scripts\python.exe models\train_forecast.py
```

### 5. Run the application

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## 📊 Application Modules

1. Dashboard
2. Add Expense
3. Transactions
4. Manage Expenses
5. AI Classifier
6. Expense Forecast
7. Reports

## 🧠 System Workflow

The user enters an expense description and amount. The classification model suggests an expense category, which the user can verify or change.

The transaction is stored in SQLite. Pandas processes the stored data, and Plotly generates interactive financial visualizations.

A separate Linear Regression model demonstrates future expense forecasting using sample historical monthly data.

Users can export monthly financial reports in CSV, Excel and PDF formats.

## 🔒 Data Privacy

Personal transaction databases, generated financial reports, virtual environments and secret configuration files are excluded from the repository.

The application creates a local SQLite database automatically.

## ⚠️ Current Limitations

- The classification model is trained on 90 synthetic expense descriptions.
- The forecasting model uses 12 synthetic monthly expense records.
- Predictions are educational estimates and are not guaranteed to be accurate.
- Forecasting is not yet connected to actual personal transaction history.
- Income and budget settings are not permanently stored.
- The current application is designed for local, single-user use.

## 🔮 Future Enhancements

- Secure user authentication
- User-specific financial databases
- Real transaction-based expense forecasting
- Persistent monthly budget settings
- Recurring expense detection
- Email budget notifications
- Mobile-friendly application
- Cloud database integration

## 👨‍💻 Developer

**VANGIMALLA SREEKAR**

B.Tech – Computer Science and Engineering (Artificial Intelligence)

Developed as a Machine Learning and personal finance management portfolio project.

## 🎯 Project Objective

To demonstrate the practical integration of Machine Learning, Natural Language Processing, database management, financial analytics and web application development in a real-world inspired software project.