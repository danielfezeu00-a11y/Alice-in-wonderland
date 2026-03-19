# To build the image
FROM python:3.11

# To define where we will work
WORKDIR /app


COPY requirements.txt .
# Install the requirements with the requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
# Run the dependancie needed to use nltk
RUN python -m nltk.downloader punkt stopwords
# Copy the rest of the project
COPY . .
# Needs to be run only once for nltk
RUN python -m nltk.downloader punkt_tab
RUN python -m nltk.downloader stopwords
# Define the default command (using python, bookworm.py)
ENTRYPOINT ["python", "bookworm.py"] 