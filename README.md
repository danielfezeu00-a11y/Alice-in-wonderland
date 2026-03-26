# Alice Project – README

## Commit Norm
Format:  
```bash
"Type (file_name): what you did exactly"
```
Exemple:
```bash
"Delete (test.py): remove useless file"
```

## First time opening the project
If this is your first time opening the project, you must **build the Docker image** and **run the container**:  
```bash
docker build -t alicia .
```
If the book image has already been built, you only need to run:
```bash
docker run alicia "command"
```
Exemple:
```bash
docker run alicia --lexdiv 1
```
## Project structure

- `png/`            -> Diagrams for each command
- `bookworm.py`     -> Main script (all features & CLI commands)
- `Dockerfile`      -> Build and run the project in a container
- `README.md`       -> Project documentation
- `requirements.txt`-> Python dependencies (used for Docker build)
- `dashboard.py`    -> Website

## Organizing bookworm.py

### Beginning of an exercise
To mark the start of an exercise:
```bash
First line: separator 
# ==============================================================================
Second line: exercise number and name

Exemple :
# ==============================================================================
# 1- Lexical diversity measurements
```
### End of an exercise

To mark the end of an exercise:
```bash
# ==============================================================================
```

### Creating a session within an exercise

To separate different sections inside the same exercise:

```bash
# ------------------------------------------------------------------------------
```
Every error should be handled with functions. At the end, handle all possible calls.

### Possible commands

```bash
docker run alicia --lexdiv "Book ID"
docker run alicia --topics "Book ID"
docker run alicia --entities "Book ID"
docker run alicia --summarize "Book ID"
docker run alicia --similar "Book ID"
docker run alicia --info "Book ID"
docker run alicia --card "Book ID"
docker run alicia --wordcloud "Book ID"
docker run -p 8501:8501 alicia streamlit run dashboard.py
```
Book ID must be a positive integer.

## Features

### 1- Lexical diversity measurements

Measures of:
- total number of word tokens
- number of unique word tokens
- number of word tokens occurring only once
- number of unique words tokens divided by number of word tokens
- mean number of characters per word token
- number of word token divided by number of unique word tokens

### 2- Topic modeling

Find 10 most representative words per topic

### 3- Named Entities recognition avec spaCy

Get characters and locations

### 4- Book summarization

Get a short summary

### 5- Books similarity

Get 5 similar books from a list of given books

### 6- More information

Get:
- ID of book
- author
- bookshelves

### 7- Book cards

Display using last features:
- More informations
- Lexical diversity
- Topics
- Entities recognition
- Summarization
- Books similarity

### # Special Streamlit

Special section only used by streamlit to make it run faster :
- Return 20 characters maximum
- Return 20 locations maximum

### Calls

Section used to call function <br>
Exemple:
```bash
if args.lexdiv:
    print(get_lexdiv(args.lexdiv))
```