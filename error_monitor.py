import subprocess
import time
import logging
from datetime import datetime
import os
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('error_monitor.log'),
        logging.StreamHandler()
    ]
)

def run_main_program():
    """Run the main program and monitor for errors"""
    try:
        # Run the main program
        process = subprocess.Popen(
            [sys.executable, 'main.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True
        )

        # Monitor output in real-time
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                logging.info(output.strip())

                # Check for errors in the output
                if "❌" in output or "Error" in output or "Exception" in output:
                    handle_error(output)

        # Check for any remaining errors
        stderr = process.stderr.read()
        if stderr:
            logging.error(stderr)
            handle_error(stderr)

        return process.returncode

    except Exception as e:
        logging.error(f"Error running main program: {str(e)}")
        handle_error(str(e))
        return 1

def handle_error(error_message):
    """Handle errors and attempt to fix them"""
    logging.error(f"Error detected: {error_message}")

    # Common error patterns and fixes
    error_handlers = {
        "ModuleNotFoundError": handle_missing_module,
        "ConnectionError": handle_connection_error,
        "TimeoutError": handle_timeout_error,
        "FileNotFoundError": handle_file_not_found,
        "PermissionError": handle_permission_error,
        "ValueError": handle_value_error,
        "KeyError": handle_key_error,
        "sqlite3.OperationalError": handle_db_error
    }

    # Try to match the error with a handler
    for error_type, handler in error_handlers.items():
        if error_type in error_message:
            handler(error_message)
            return

    # If no specific handler found, log the error
    logging.warning("No specific handler found for this error. Manual intervention may be required.")

def handle_missing_module(error_message):
    """Handle missing module errors"""
    module_name = error_message.split("'")[1]
    logging.info(f"Attempting to install missing module: {module_name}")

    try:
        subprocess.run([sys.executable, "-m", "pip", "install", module_name], check=True)
        logging.info(f"Successfully installed {module_name}")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to install {module_name}: {str(e)}")

def handle_connection_error(error_message):
    """Handle connection errors"""
    logging.info("Connection error detected. Retrying in 5 seconds...")
    time.sleep(5)

def handle_timeout_error(error_message):
    """Handle timeout errors"""
    logging.info("Timeout error detected. Retrying in 10 seconds...")
    time.sleep(10)

def handle_file_not_found(error_message):
    """Handle file not found errors"""
    file_path = error_message.split("'")[1]
    logging.error(f"File not found: {file_path}")

    # Attempt to recreate the file if it's a known file
    known_files = {
        'database.db': recreate_database,
        'videos/': recreate_directory,
        'audio/': recreate_directory,
        'final_videos/': recreate_directory
    }

    for pattern, handler in known_files.items():
        if pattern in file_path:
            handler(file_path)
            return

def recreate_database(file_path):
    """Recreate the database file"""
    logging.info(f"Attempting to recreate database: {file_path}")
    try:
        import db_manager
        db_manager.setup_database()
        logging.info("Database recreated successfully")
    except Exception as e:
        logging.error(f"Failed to recreate database: {str(e)}")

def recreate_directory(dir_path):
    """Recreate a directory"""
    logging.info(f"Attempting to recreate directory: {dir_path}")
    try:
        os.makedirs(dir_path, exist_ok=True)
        logging.info(f"Directory recreated successfully: {dir_path}")
    except Exception as e:
        logging.error(f"Failed to recreate directory: {str(e)}")

def handle_permission_error(error_message):
    """Handle permission errors"""
    file_path = error_message.split("'")[1]
    logging.error(f"Permission denied for file: {file_path}")
    logging.info("Please check file permissions and try again")

def handle_value_error(error_message):
    """Handle value errors"""
    logging.error("Value error detected. This might be due to invalid data")
    logging.info("Please check your input data and try again")

def handle_key_error(error_message):
    """Handle key errors"""
    logging.error("Key error detected. This might be due to missing dictionary keys")
    logging.info("Please check your data structure and try again")

def handle_db_error(error_message):
    """Handle database errors"""
    logging.info("Database error detected. Attempting to reset database...")
    try:
        import db_manager
        db_manager.setup_database()
        logging.info("Database reset successfully")
    except Exception as e:
        logging.error(f"Failed to reset database: {str(e)}")

def main():
    """Main monitoring function"""
    logging.info("Starting error monitoring system")

    while True:
        try:
            logging.info("Starting main program execution")
            return_code = run_main_program()

            if return_code == 0:
                logging.info("Main program completed successfully")
                break
            else:
                logging.warning(f"Main program exited with code {return_code}. Restarting in 5 seconds...")
                time.sleep(5)

        except KeyboardInterrupt:
            logging.info("Monitoring system stopped by user")
            break
        except Exception as e:
            logging.error(f"Unexpected error in monitoring system: {str(e)}")
            time.sleep(10)

if __name__ == "__main__":
    main()