# Sales Data Analysis

A desktop application that helps users **record, manage and analyze their sales**. Sales are saved permanently in a SQLite database, and an analysis tab shows key numbers and charts that make the data easy to understand.

Built with **Python**, **Tkinter**, **SQLite**, **pandas** and **matplotlib**.

---

## Screenshots

**Sales Records tab**

![Sales Records](screenshots/sales_records.png)

**Analysis tab: monthly trend**

![Monthly Trend](screenshots/analysis_trend.png)

**Analysis tab: sales by category**

![Category Share](screenshots/analysis_category.png)

---

## Features

**Sales Records**
- Add daily sales (date, product, category, quantity, unit price)
- Total of each sale is calculated automatically (quantity x unit price)
- Edit and delete any saved record
- Categorize sales (Electronics, Grocery, Clothing, Home & Kitchen, Stationery, Other)
- Calculate total sales of any month
- Sales history table, newest first, with a category filter
- Summary cards: sales this month, all-time sales and total records
- Records are saved permanently using SQLite
- Input checks for wrong date, quantity or price

**Analysis and Charts**
- Key numbers: total revenue, total orders, units sold, average sale value, best product, best category and best month
- Monthly Sales Trend (line chart)
- Sales by Category (pie chart)
- Top 5 Products (bar chart)
- Sales by Day of Week (bar chart)

**Extra tools**
- **Load Sample Data** button adds 200 sample records so the charts can be tried immediately
- **Export CSV** button saves all records to a CSV (Comma Separated Values) file that opens in Excel
- **Delete All** button clears every record (asks for confirmation first)

---

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python 3 | Main programming language |
| Tkinter | Creates the GUI (Graphical User Interface) |
| SQLite (`sqlite3` module) | Stores the sales records in a database file |
| pandas | Reads the data and does the calculations |
| matplotlib | Draws the charts |

Tkinter and `sqlite3` come built into Python. Only **pandas** and **matplotlib** need to be installed.

---

## Requirements

- Python 3.8 or higher
- pandas and matplotlib (listed in `requirements.txt`)

**Linux users:** if Tkinter is missing, install it with:

```bash
sudo apt install python3-tk
```

---

## How to Run

1. Download or clone the project:

```bash
git clone https://github.com/your-username/sales-data-analysis.git
cd sales-data-analysis
```

2. Install the required libraries:

```bash
pip install -r requirements.txt
```

3. Start the program:

```bash
python main.py
```

On some systems the commands are `pip3` and `python3`.

The database file `sales.db` is created automatically the first time the program runs.

**Quick try:** click **Load Sample Data** on the Sales Records tab, then open the **Analysis & Charts** tab.

---

## How to Use

| Task | Steps |
|------|-------|
| Add a sale | Fill in the form and click **Add** |
| Edit a sale | Click a row in the history table, change the values, then click **Update** |
| Delete a sale | Click a row in the history table, then click **Delete** and confirm |
| See a monthly total | Type the month as `YYYY-MM` (example: `2026-12`) and click **Show** |
| Filter history | Choose a category in the **Filter by category** box |
| See charts | Open the **Analysis & Charts** tab and choose a chart from the list |
| Save data to Excel | Click **Export CSV** |

**Rules for input:**
- Date format must be `YYYY-MM-DD` (example: `2026-12-15`)
- Product name cannot be empty
- Quantity must be a whole number greater than 0
- Unit price must be a number greater than 0

---

## Project Structure

```
sales-data-analysis/
│
├── main.py              # Window (GUI) of the application - run this file
├── database.py          # All SQLite code (add, edit, delete, read, sample data)
├── analysis.py          # pandas calculations and matplotlib charts
├── sales.db             # Database file (created automatically, not uploaded to GitHub)
├── screenshots/         # Pictures used in this README
├── requirements.txt     # Libraries to install
├── .gitignore           # Files that Git should ignore
├── LICENSE              # MIT License
└── README.md            # Project information
```

The code is split into three files so that each file has one clear job:
- `main.py` only builds the screen and reacts to button clicks.
- `database.py` only talks to SQLite.
- `analysis.py` only calculates numbers and draws charts.

---

## Database Design

The app uses one table named `sales`:

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER (Primary Key, auto increment) | Unique number of each record |
| `date` | TEXT | Date of the sale (`YYYY-MM-DD`) |
| `product` | TEXT | Name of the product sold |
| `category` | TEXT | Category of the product |
| `quantity` | INTEGER | Number of units sold |
| `unit_price` | REAL | Price of one unit |
| `total` | REAL | Quantity x unit price |

---

## How It Works (Short Explanation)

1. When the program starts, it connects to `sales.db` and creates the `sales` table if it does not exist.
2. Every Add, Update or Delete action runs an SQL (Structured Query Language) command and saves the change immediately.
3. The monthly total is found by adding up the `total` of all records whose date starts with the chosen `YYYY-MM`.
4. For analysis, pandas reads the whole table into a DataFrame (a table in memory). It groups the data by month, category, product or weekday and adds up the totals.
5. matplotlib draws the chart from the grouped data, and Tkinter shows it inside the window.

---

## Future Improvements

- Sales target for each month with a progress bar
- Date range filter for the charts
- Save charts as image files
- Search box for product names
- Dark mode

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## Author

**Your Name**
GitHub: [your-username](https://github.com/your-username)
