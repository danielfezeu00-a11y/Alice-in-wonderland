# To build the image
FROM python:3.11

# To define where we will work
WORKDIR /app

COPY requirements.txt .
# Install the requirements with the requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Download NLTK resources
RUN python -m nltk.downloader punkt punkt_tab stopwords

# Download spacy english model
RUN python -m spacy download en_core_web_lg

# Copy the rest of the project
COPY . .

# Define the default command
ENTRYPOINT ["python", "exercice3.py"]
