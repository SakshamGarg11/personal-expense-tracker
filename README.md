# Personal Expense Tracker

A desktop-based expense management application built with **Python, Tkinter, SQLite and Matplotlib**. It is suitable as a BCA mini-project and can be extended for a final-year project.

## Features
- Add, view, update and delete expense records (CRUD).
- Store records persistently in a local SQLite database.
- Categorize expenses (Food, Travel, Shopping, Bills, Education, Entertainment, Health and Other).
- Search by description or notes.
- Filter transactions by category.
- Calculate the total for the currently displayed/filtered transactions.
- Display a pie chart showing spending by category.
- Validate amounts and dates before saving.

## Requirements
- Python 3.9+
- Tkinter (usually included with standard Python installations)
- Matplotlib (only needed for the chart)

## Run the project
1. Extract the ZIP file.
2. Open a terminal in the project folder.
3. Optional: install chart support:
   ```bash
   pip install -r requirements.txt
   ```
4. Run:
   ```bash
   python app.py
   ```

The SQLite database file `expenses.db` is created automatically in the same folder the first time the application runs.

## Database design

Table: `expenses`

| Field | Type | Description |
|---|---|---|
| id | INTEGER PRIMARY KEY | Unique expense ID |
| title | TEXT | Expense description |
| amount | REAL | Expense amount |
| category | TEXT | Expense category |
| expense_date | TEXT | Date in YYYY-MM-DD format |
| notes | TEXT | Optional notes |

## Concepts demonstrated
- Python functions, classes and exception handling
- Tkinter GUI widgets and event handling
- SQLite database connectivity and SQL queries
- CRUD operations
- Input validation
- Filtering, aggregation (`SUM`, `GROUP BY`) and data visualization

## Possible future enhancements
- Monthly budget and budget alerts
- Monthly/yearly reports
- Export to CSV or PDF
- Password-protected user accounts
- Recurring expenses
- Dashboard with monthly comparisons

## Resume description
**Personal Expense Tracker | Python, SQLite, Tkinter, Matplotlib**
- Developed a desktop application to record, update, delete and categorize personal expenses.
- Integrated SQLite for persistent storage and implemented search and category-based filtering.
- Added spending summaries and category-wise visualization to help users understand expense patterns.

Only list features you have personally run, tested and can explain in an interview.
