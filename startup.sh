# Creates a virtual environment, activates it, installs all dependencies, then initialises the database.
python3 -m venv venv
source "venv/bin/activate"
pip install -r requirements.txt
flask db upgrade