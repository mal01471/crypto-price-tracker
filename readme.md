# Install dependencies
pip install requests psycopg2-binary python-dotenv

# Set up your .env file
cp .env.example .env  # add your DB credentials

# Run the pipeline
python main.py