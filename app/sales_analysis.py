import csv
import os
from abc import ABC, abstractmethod
from typing import Optional
from collections.abc import Sized
import logging

# Singleton Pattern for the database connection
class DatabaseConnection:
    """Manages a single centralised database connection across the application.

    Implements the Singleton design pattern to ensure only one instance
    exists, simulating a connection to the centralised POS database.
    """

    _instance: Optional["DatabaseConnection"] = None

    def __new__(cls) -> "DatabaseConnection":
        #Create or return the existing singleton instance.
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance.connect_to_db()
        return cls._instance

    def connect_to_db(self) -> None:
        print("Connecting to the centralized database...")


# Factory Method Pattern for the data loader
class DataLoader(ABC):
    """Abstract base class defining the interface for all data loaders.

    Implements the Factory Method pattern — concrete subclasses provide
    specific file-type loading implementations.
    """

    @abstractmethod
    def load_data(self, source: str) -> list[dict]:
        pass


class CSVLoader(DataLoader):
    """Concrete data loader that reads sales data from a CSV file.

    Validates required columns, parses weekly sales into a list,
    computes monthly totals, and skips rows with invalid data.
    """

    def load_data(self, source: str) -> list[dict]:
        print(f"Loading data from CSV file: {source}")
        data: list[dict] = []
        required_columns = ['branch', 'product', 'price']
        weekly_sales_columns = [f'sales_week_{i}' for i in range(1, 5)]
        all_columns = required_columns + weekly_sales_columns

        # Check if file exists
        if not os.path.exists(source):
            error_msg = f"Error: The file '{source}' does not exist."
            print(error_msg)
            logging.error(error_msg)
            return data

        try:
            with open(source, mode='r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                fieldnames = reader.fieldnames or []
                missing_columns = [col for col in all_columns if col not in fieldnames]
                if missing_columns:
                    error_msg = f"Missing required columns: {', '.join(missing_columns)}"
                    logging.error(error_msg)
                    return data

                for row in reader:
                    try:
                        # Validate and convert data
                        price = int(row['price'])
                        weekly_sales = [int(row.get(f'sales_week_{i}', 0)) for i in range(1, 5)]
                        monthly_sales = sum(weekly_sales)
                    except ValueError as e:
                        error_msg = f"Invalid data in row: {row}. Error: {e}"
                        logging.error(error_msg)
                        continue

                    data.append({
                        "branch": row['branch'],
                        "product": row['product'],
                        "monthly_sales": monthly_sales,
                        "weekly_sales": weekly_sales,
                        "price": price
                    })

        except (UnicodeDecodeError, csv.Error) as e:
            error_msg = f"Invalid CSV file. Error: {e}"
            logging.error(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error occurred while processing the file: {e}"
            logging.error(error_msg)

        return data


class DataLoaderFactory:
    """Factory that creates the appropriate DataLoader for a given file type.

    Implements the Factory Method pattern — new file types can be supported
    by adding cases without modifying existing loader classes.
    """

    CSV_TYPE = 'csv'

    @staticmethod
    def create_loader(file_type: str) -> DataLoader:
        if file_type == DataLoaderFactory.CSV_TYPE:
            return CSVLoader()
        else:
            raise ValueError(f"Unsupported file type: {file_type}")


# Observer Pattern for the Notifier
class DataNotifier:
    """Subject in the Observer pattern — notifies registered observers of events.

    Observers are called when data is loaded or analysis results are produced.
    """

    def __init__(self) -> None:
        """Initialise with an empty observer list."""
        self.observers: list = []

    def add_observer(self, observer: object) -> None:
        self.observers.append(observer)

    def notify_observers(self, data: object, event_type: str) -> None:
        for observer in self.observers:
            observer.update(data, event_type)


class AnalysisLogger:
    """Observer that logs data-load and analysis events to console and optionally a file.

    Implements the Observer pattern's update interface. Uses Python's logging
    module with handler deduplication to prevent repeated output across
    multiple instantiations.
    """

    def __init__(self, log_to_file: bool = False) -> None:
        self.logger = logging.getLogger('SalesAnalysis')
        self.logger.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

        # Prevent duplicate handlers across multiple instantiations
        existing_types = {type(h) for h in self.logger.handlers}

        if log_to_file and logging.FileHandler not in existing_types:
            file_handler = logging.FileHandler('analysis_log.txt')
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

        if logging.StreamHandler not in existing_types:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)

    def update(self, data: object, event_type: str) -> None:
        if event_type == 'data_loaded':
            if isinstance(data, Sized):
                self.logger.info(f"Data successfully loaded: {len(data)} records.")
            else:
                self.logger.info("Data loaded.")
        elif event_type == 'analysis_result':
            self.logger.info(f"Analysis Result: {data}")


# Strategy Pattern for the Analysis Strategy
class AnalysisStrategy(ABC):
    """Abstract base class for all analysis strategies.

    Implements the Strategy pattern — each concrete subclass encapsulates
    a specific analysis algorithm that can be selected and swapped at runtime.
    """

    @abstractmethod
    def analyze(self, data: list[dict]) -> str:
        pass


class MonthlySalesAnalysis(AnalysisStrategy):
    """Calculates total monthly sales for each branch across all products."""

    def analyze(self, data: list[dict]) -> str:
        if not data:
            return "Monthly Sales Analysis per Branch:\n  No data available."
        branch_totals: dict[str, int] = {}
        for item in data:
            branch = item['branch']
            branch_totals[branch] = branch_totals.get(branch, 0) + item['monthly_sales']
        result = "Monthly Sales Analysis per Branch:\n"
        for branch, total in sorted(branch_totals.items()):
            result += f"  {branch}: ${total}\n"
        grand_total = sum(branch_totals.values())
        result += f"  Total (all branches): ${grand_total}"
        return result


class WeeklySalesAnalysis(AnalysisStrategy):
    """Calculates weekly sales totals across the entire supermarket network."""

    def analyze(self, data: list[dict]) -> str:
        if not data:
            return "Weekly Sales Analysis (Supermarket Network):\n  No data available."
        num_weeks = len(data[0]['weekly_sales'])
        week_totals: list[int] = [0] * num_weeks
        for item in data:
            for i, sale in enumerate(item['weekly_sales']):
                week_totals[i] += sale
        total = sum(week_totals)
        average = total / num_weeks if num_weeks else 0
        result = "Weekly Sales Analysis (Supermarket Network):\n"
        for i, total_week in enumerate(week_totals, 1):
            result += f"  Week {i}: ${total_week}\n"
        result += f"  Total ({num_weeks} weeks): ${total}\n"
        result += f"  Average per week: ${average:.2f}"
        return result


class ProductPreferenceAnalysis(AnalysisStrategy):
    """Identifies the most preferred product by total monthly sales volume."""

    def analyze(self, data: list[dict]) -> str:
        product_counts: dict[str, int] = {}
        for item in data:
            product = item['product']
            product_counts[product] = product_counts.get(product, 0) + item['monthly_sales']
        most_preferred_product = max(product_counts.items(), key=lambda x: x[1], default=("None", 0))
        return f"Most preferred product: {most_preferred_product[0]} with sales of {most_preferred_product[1]}"


class PriceAnalysis(AnalysisStrategy):
    """Lists the price of each distinct product across the network."""

    def analyze(self, data: list[dict]) -> str:
        if not data:
            return "Price Analysis per Product:\n  No data available."
        product_prices: dict[str, int] = {}
        for item in data:
            product = item['product']
            if product not in product_prices:
                product_prices[product] = item['price']
        result = "Price Analysis per Product:\n"
        for product, price in sorted(product_prices.items()):
            result += f"  {product}: ${price}\n"
        return result.strip()


class SalesDistributionAnalysis(AnalysisStrategy):
    """Shows the distribution of total sales across branches as amounts and percentages."""

    def analyze(self, data: list[dict]) -> str:
        if not data:
            return "Sales Distribution by Branch:\n  No data available."
        branch_totals: dict[str, int] = {}
        for item in data:
            branch = item['branch']
            branch_totals[branch] = branch_totals.get(branch, 0) + item['monthly_sales']
        grand_total = sum(branch_totals.values())
        result = "Sales Distribution by Branch:\n"
        for branch, total in sorted(branch_totals.items(), key=lambda x: x[1], reverse=True):
            percentage = (total / grand_total * 100) if grand_total else 0
            result += f"  {branch}: ${total} ({percentage:.1f}%)\n"
        return result.strip()


# Strategy registry — add new analyses here without touching SalesDataCLI
ANALYSIS_REGISTRY: list[tuple[str, type[AnalysisStrategy]]] = [
    ("Monthly Sales Analysis",      MonthlySalesAnalysis),
    ("Weekly Sales Analysis",        WeeklySalesAnalysis),
    ("Product Preference Analysis",  ProductPreferenceAnalysis),
    ("Price Analysis",               PriceAnalysis),
    ("Sales Distribution Analysis",  SalesDistributionAnalysis),
]


# Command Pattern for the CLI Commands
class Command(ABC):
    """Abstract base class for all CLI commands.

    Implements the Command pattern — encapsulates a request as an object,
    decoupling the invoker from the object performing the action.
    """

    @abstractmethod
    def execute(self) -> None:
        """Execute the encapsulated command."""
        pass


class AnalysisCommand(Command):
    """Concrete command that executes a specific analysis strategy on a dataset.

    Wraps an AnalysisStrategy with its data, logger, and notifier so the
    invoker (SalesDataCLI) does not need to know about strategy internals.
    """

    def __init__(
        self,
        strategy: AnalysisStrategy,
        data: list[dict],
        logger: AnalysisLogger,
        notifier: DataNotifier
    ) -> None:
        self.strategy = strategy
        self.data = data
        self.logger = logger
        self.notifier = notifier

    def execute(self) -> None:
        """Run the strategy, print the result, and notify all observers."""
        result = self.strategy.analyze(self.data)
        print(result)
        self.notifier.notify_observers(result, 'analysis_result')


# Application (Main CLI)
class SalesDataCLI:
    """Command-line interface for the Sampath Food City Sales Analysis System.

    Orchestrates data loading, input validation, menu display, and analysis
    execution. Uses all five design patterns: Singleton, Factory, Observer,
    Strategy, and Command.
    """

    def __init__(self) -> None:
        """Initialise the CLI and wire up all components."""
        self.db = DatabaseConnection()
        self.logger = AnalysisLogger(log_to_file=True)
        self.notifier = DataNotifier()
        self.notifier.add_observer(self.logger)

    @staticmethod
    def validate_data(data: list[dict]) -> bool:
        required_columns = {"branch", "product", "price", "monthly_sales", "weekly_sales"}
        if not data:
            print("Error: No data found in the file.")
            return False
        missing_columns = required_columns - set(data[0].keys())
        if missing_columns:
            print(f"Error: Missing required columns: {', '.join(missing_columns)}")
            return False
        return True

    def load_data(self, source: str) -> list[dict]:
        loader = DataLoaderFactory.create_loader(DataLoaderFactory.CSV_TYPE)
        return loader.load_data(source)

    def display_menu(self) -> None:
        """Print the analysis menu options derived from the ANALYSIS_REGISTRY."""
        print("\n--- Sales Data Analysis Menu ---")
        for i, (label, _) in enumerate(ANALYSIS_REGISTRY, 1):
            print(f"{i}. {label}")
        print(f"{len(ANALYSIS_REGISTRY) + 1}. Exit")

    def get_valid_choice(self) -> str:
        max_choice = len(ANALYSIS_REGISTRY) + 1
        exit_choice = str(max_choice)
        valid_choices = [str(i) for i in range(1, max_choice)]
        while True:
            try:
                choice = input(f"Enter your choice (1-{max_choice}): ").strip()
                if choice == exit_choice:
                    return choice
                elif choice in valid_choices:
                    return choice
                else:
                    print(f"Error: Invalid choice. Please enter a number between 1 and {max_choice}.")
            except ValueError:
                print("Error: Invalid input. Please enter a valid number.")

    def run_analysis(self, choice: str, data: list[dict]) -> None:
        index = int(choice) - 1
        if 0 <= index < len(ANALYSIS_REGISTRY):
            _, strategy_class = ANALYSIS_REGISTRY[index]
            strategy = strategy_class()
            command = AnalysisCommand(strategy, data, self.logger, self.notifier)
            command.execute()
        else:
            print("Error: Invalid choice. Please try again.")

    def handle_file_not_found(self, retries: int = 3) -> Optional[str]:
        for attempt in range(1, retries + 1):
            retry = input(
                f"The file does not exist. ({attempt}/{retries}) "
                f"Would you like to input a new file path? (y/n): "
            ).strip().lower()
            if retry == 'y':
                new_file_path = input("Please enter the new file path: ").strip()
                return new_file_path
            elif retry == 'n':
                print("Exiting the application. Goodbye!")
                return None
            else:
                print("Invalid input. Please enter 'y' for yes or 'n' for no.")
        print("Exceeded maximum retries. Exiting the application.")
        return None

    def run(self) -> None:
        """Main application loop — load data, then serve the analysis menu until exit."""
        print("Welcome to the Sales Data Analysis CLI")

        # Path to the CSV file, resolved relative to this script's location
        source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sales_data.csv")

        # Enforce a total retry limit across all file-not-found attempts
        max_total_retries = 3
        retries_used = 0
        while not os.path.exists(source):
            if retries_used >= max_total_retries:
                print("Exceeded maximum retries. Exiting the application.")
                return
            print(f"Error: The file '{source}' does not exist.")
            source = self.handle_file_not_found(retries=max_total_retries - retries_used)
            if not source:
                return
            retries_used += 1

        data = self.load_data(source)
        if not data:
            print("No valid data loaded. Please check your CSV file and try again.")
            return

        if not self.validate_data(data):
            print("Error: Data validation failed. Exiting the application.")
            return

        # Notify observers that data has been loaded successfully
        self.notifier.notify_observers(data, 'data_loaded')

        # Main menu loop
        while True:
            self.display_menu()
            choice = self.get_valid_choice()

            if choice == str(len(ANALYSIS_REGISTRY) + 1):
                print("Exiting the application. Goodbye!")
                return
            else:
                self.run_analysis(choice, data)


# Run the application
if __name__ == "__main__":
    app = SalesDataCLI()
    app.run()
