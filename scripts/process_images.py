import sys
import os
import sqlite3
import subprocess

# Add the project root to the Python path to allow importing the config
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
from config import config

# Get the database path from the config
DATABASE_PATH = config[os.getenv('FLASK_CONFIG', 'default')].DATABASE_PATH
UPLOAD_FOLDER = config[os.getenv('FLASK_CONFIG', 'default')].UPLOAD_FOLDER
MESHROOM_PATH = '/app'
MESHROOM_EXECUTABLE = config[os.getenv('FLASK_CONFIG', 'default')].MESHROOM_EXECUTABLE

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def update_project_status(session_id, status):
    """Updates the status of a project in the database."""
    conn = get_db_connection()
    conn.execute(
        'UPDATE projects SET status = ? WHERE session_id = ?',
        (status, session_id)
    )
    conn.commit()
    conn.close()
    print(f"Project status updated to '{status}' for session {session_id}")

def process_images(image_directory, session_id):
    """
    Triggers the Meshroom processing pipeline on the given image directory.
    """
    print(f"Processing images in directory: {image_directory} for session {session_id}")
    output_directory = os.path.join(UPLOAD_FOLDER, session_id, 'output')
    os.makedirs(output_directory, exist_ok=True)

    # Construct the Meshroom command with verbose logging
    pipeline_file = os.path.abspath(os.path.join(MESHROOM_PATH, 'meshroom', 'photogrammetry.mg'))
    command = [
        MESHROOM_EXECUTABLE,
        '--pipeline', pipeline_file,
        '--input', os.path.abspath(image_directory), # Use absolute path for input as well
        '--paramOverrides', f'CopyFiles_1.output={os.path.abspath(output_directory)}',
        '--verbose', 'info',
    ]

    process = None
    try:
        # Set the PYTHONPATH to ensure Meshroom can find its modules
        env = os.environ.copy()
        env['PYTHONPATH'] = f"{env.get('PYTHONPATH', '')}:{MESHROOM_PATH}"

        # Execute the Meshroom command from the Meshroom directory
        process = subprocess.run(command, check=True, env=env, capture_output=True, text=True, cwd=MESHROOM_PATH)

        # Always print output for debugging
        print("Meshroom STDOUT:\n", process.stdout)
        print("Meshroom STDERR:\n", process.stderr)

        # Update the project status to 'complete'
        update_project_status(session_id, 'complete')

    except subprocess.CalledProcessError as e:
        print(f"Error processing images for session {session_id}: {e}")
        print(f"Stderr: {e.stderr}")
        print(f"Stdout: {e.stdout}")
        update_project_status(session_id, 'failed')
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        if process:
            print("Meshroom STDOUT:\n", process.stdout)
            print("Meshroom STDERR:\n", process.stderr)
        update_project_status(session_id, 'failed')


if __name__ == "__main__":
    if len(sys.argv) > 2:
        image_dir = sys.argv[1]
        session_id = sys.argv[2]
        process_images(image_dir, session_id)
    else:
        print("Usage: python process_images.py <image_directory> <session_id>")
