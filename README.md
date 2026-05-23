# Sales Analysis System — Sampath Food City (PVT) Ltd

A command-line interface application for monthly sales data analysis, built using Python with SOLID principles and multiple design patterns.

## Features

The system provides the following analyses:

- Monthly sales analysis for each branch
- Weekly sales analysis across the supermarket network
- Product preference analysis based on total sales
- Product price analysis
- Sales distribution analysis with percentage contribution by branch

## Technologies Used

- Python 3.11+
- CSV data processing
- Object-Oriented Programming (OOP)
- SOLID Design Principles
- Design Patterns

## Requirements

- Python 3.11+

## Running the application

```bash
cd app
python sales_analysis.py
```

## Menu options

| Option | Analysis |
|--------|----------|
| 1 | Monthly sales per branch |
| 2 | Weekly sales totals and average across the network |
| 3 | Most preferred product by total sales |
| 4 | Price of each product |
| 5 | Sales distribution by branch (with percentages) |
| 6 | Exit |

## Running the tests

From the project root:

```bash
python -m unittest discover -s app/tests -v
```

25 tests across 9 test classes.

## CI/CD

GitHub Actions runs the full test suite automatically on every push and pull request. See `.github/workflows/python-app.yml`.

## Design patterns used

- **Singleton** — `DatabaseConnection`: ensures a single centralised database connection
- **Factory Method** — `DataLoaderFactory` / `CSVLoader`: abstracts data source creation
- **Observer** — `DataNotifier` / `AnalysisLogger`: notifies registered observers on data load and analysis events
- **Strategy** — `AnalysisStrategy` and subclasses: swappable analysis algorithms
- **Command** — `AnalysisCommand`: encapsulates each analysis execution as an object

## SOLID Principles Applied
- **Single Responsibility Principle (SRP)** – Classes are designed around focused responsibilities.
- **Open/Closed Principle (OCP)** – New analyses can be added without modifying existing code.
- **Liskov Substitution Principle (LSP)** – Analysis implementations can replace the base strategy.
- **Interface Segregation Principle (ISP)** – Small focused interfaces are used throughout the system.
- **Dependency Inversion Principle (DIP)** – Components depend on abstractions rather than concrete implementations.

## Project structure

```
sales-analysis-system/
  app/
    sales_analysis.py     # Main application (all 5 design patterns)
    sales_data.csv        # Sample data (4 branches, 3 products, 4 weeks)
    tests/
      test_sales_data.py  # 25 unit and integration tests
  .github/
    workflows/
      python-app.yml      # GitHub Actions CI pipeline
  .gitignore
  .gitattributes
  README.md
```