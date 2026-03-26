from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from wordcloud import WordCloud, STOPWORDS
from nltk.tokenize import word_tokenize
from sklearn.decomposition import NMF
from nltk.corpus import stopwords
from collections import Counter
import urllib.request
import urllib.error
import argparse
import pickle
import spacy
import math
import json
import csv
import re
import os

# ------------------------------------------------------------------------------
# Make sur that arguments will be on the right form

def good_form_int(value):
    
    if '.' in value: # not a float
        raise argparse.ArgumentTypeError(f"'{value}' is not a valid book ID (must be an integer)")

    if any(letter.isalpha() for letter in value): # no letter in value
        raise argparse.ArgumentTypeError(f"'{value}' is not a valid book ID (must not contain letters)")

    try:
        int_value = int(value)

    except ValueError: # impossible to change it to int (normally it won't raise this error)
        raise argparse.ArgumentTypeError(f"'{value}' is not a valid book ID")
    
    if int_value <= 0:
        raise argparse.ArgumentTypeError(f"'{value}' is not a valid book ID (must be positive)")

    return int_value

# ------------------------------------------------------------------------------
# Cleaning the header, the footer, spaces, tabulations

def clean_foot_head(text):
    if not text:
        raise ValueError("This book is empty")
    start_header = "*** START OF THE PROJECT GUTENBERG EBOOK"
    end = "*** END OF THE PROJECT GUTENBERG EBOOK"

    start_header_position = text.find(start_header)
    end_position = text.find(end)

    if start_header_position != -1 and end_position != -1: # return -1 if there is no start or end
        text = text[start_header_position+3:end_position]
    else:
        book_text = text

    start = "***"
    start_position = text.find(start)
    if start_position != -1:
        book_text = text[start_position+3:]
    else:
        book_text = text
    if not book_text:
        raise ValueError("This book only have header/footer")

    book_text = " ".join(book_text.split()) # remove all useless spaces
    return book_text

# ------------------------------------------------------------------------------

def clean_lexdiv(text):
    words = word_tokenize(text)
    token_with_words_2_letters = [word.lower() for word in words if word.isalpha()]  # specific to lexdiv to keep all words
    return token_with_words_2_letters

# ------------------------------------------------------------------------------
# Make the text in lower case and remove char if not a letter
def clean(text):
    stop_words = set(stopwords.words('english'))
    words = word_tokenize(text)
    
    tokens = [
        word.lower() for word in words if word.isalpha() and word.lower() not in stop_words and len(word) > 2
        # only keep word if is in words
        # remove stopwords
        # remove shorts words
    ]
    return tokens


# ------------------------------------------------------------------------------
# fetch the book

def fetch_book(book_id):
    url = f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt"
    try:
        with urllib.request.urlopen(url) as response:
            book = response.read().decode('utf-8')
        if book.strip() == "":
            raise ValueError(f"There is no book with ID: {book_id}")
        return book
    except urllib.error.HTTPError:
        print(f"Book {book_id} not found")
        exit(1) # exit the program 

# ------------------------------------------------------------------------------
# dictonnary we have to compare to

dictionnary_of_book = {
    11 : "Alice's Adventures in Wonderland",
    12 : "Through the Looking-Glass",
    16 : "Peter Pan Children",
    55 : "The Wonderful Wizard of Oz",
    113 : "The Secret Garden",
    120 : "Treasure Island",
    236 : "The Jungle Book",
    108 : "The Return of Sherlock Holmes",
    834 : "The Memoirs of Sherlock Holmes",
    863 : "The Mysterious Affair at Styles",
    1661 : "The Adventures of Sherlock Holmes",
    61262 : "Poirot Investigates",
    69087 : "The murder of Roger Ackroyd",
    70114 : "The Big Four",
    35 : "The Time Machine",
    36 : "The War of the Worlds",
    84 : "Frankenstein; Or, The Modern Prometheus",
    159 : "The island of Doctor Moreau",
    164 : "Twenty Thousand Leagues under the Sea",
    345 : "Dracula",
    68283 : "The call of Cthulhu"
}

# -------------------------------------------------------------------
# similar, recommendation for top 5 print like [title1, title2, ...]

def recommendations(book_id, reference_books_ids):
    # take the book from given id
    target_text = fetch_book(book_id)
    if not target_text:
        return []

    target_text = clean_foot_head(target_text)
    target_text = " ".join(clean(target_text)) # TfidfVectorizer need phrase not token

    # take all books from our dictionnary
    ref_texts = []
    valid_ref_ids = [] # if we ask with the same id as one of our list
    for ref_id in reference_books_ids:
        if book_id == ref_id:
            continue
        text = fetch_book(ref_id)
        text = clean_foot_head(text)
        text = " ".join(clean(text)) # TfidfVectorizer need phrase not token
        ref_texts.append(text)
        valid_ref_ids.append(ref_id)

    # build the thing we have to analyse
    have_to_analyse = [target_text] + ref_texts

    # TfidfVectorizer
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(have_to_analyse) # fit and transform at the same time 

    # Similarities
    similarities = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1:]).flatten() # allow to get vector and flatten allow to see it on 1D, not in matrice
    top_5 = similarities.argsort()[::-1][:5]

    # Return list
    recommendations = []
    for i in top_5:
        ref_id = valid_ref_ids[i] # here we use the right list of id 
        title = dictionnary_of_book.get(ref_id, "Invalid ID") # if id not in our list it will print f"..."
        recommendations.append(title)
    return recommendations
# -------------------------------------------------------------------
CATALOG_URL = "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv"
CATALOG = {}
# take the catalog
def load_catalog():
    global CATALOG
    if CATALOG:
        return CATALOG

    with urllib.request.urlopen(CATALOG_URL) as response:
        lines = response.read().decode("utf-8").splitlines()
        reader = csv.DictReader(lines)

        for row in reader:
            text_id = row.get("Text#")
            if text_id:
                try:
                    CATALOG[int(text_id)] = row
                except ValueError:
                    continue  # ignore invalid IDs that cannot be converted to int

    return CATALOG
# cleaning the authors
def clean_author(author_raw):
    if not author_raw:
        return "Unknown"
    # remove year and following info
    author_clean = re.sub(r',\s*\d{4}.*', '', author_raw)
    return author_clean.strip()
# clean bookshelves
def clean_bookshelves(bookshelves_raw):
    if not bookshelves_raw:
        return []
    items = [re.sub(r'^Category:\s*', '', item.strip()) 
             for item in bookshelves_raw.split(";") if item.strip()]
    return items

def get_info(book_id):
    catalog = load_catalog()
    row = catalog.get(book_id)

    if row:
        return {
            "id": str(book_id),
            "authors": clean_author(row.get("Authors", "Unknown")),
            "bookshelves": clean_bookshelves(row.get("Bookshelves", ""))
        }
    book = fetch_book(book_id)

    author_match = re.search(r'Author:\s*(.*)', book)
    bookshelf_match = re.search(r'Bookshelves?:\s*(.*)', book)

    author = clean_author(author_match.group(1)) if author_match else "Unknown"
    bookshelf = clean_bookshelves(bookshelf_match.group(1)) if bookshelf_match else []

    return {
        "id": str(book_id),
        "authors": author,
        "bookshelves": bookshelf
    }
# ==============================================================================
# 0- Environnement

parser = argparse.ArgumentParser()

parser.add_argument("--lexdiv", type=good_form_int)
parser.add_argument("--topics", type=good_form_int)
parser.add_argument("--entities", type=good_form_int)
parser.add_argument("--summarize", type=good_form_int)
parser.add_argument("--similar", type=good_form_int)
parser.add_argument("--info", type=good_form_int)
parser.add_argument("--card", type=good_form_int)
parser.add_argument("--wordcloud", type=good_form_int)
parser.add_argument("--author", type=str)
parser.add_argument("--subject", type=str)

args = parser.parse_args()

# ==============================================================================
# 1- Lexical diversity measurements

def get_lexdiv(book_id):

    book = fetch_book(book_id)
    clean_book = clean_lexdiv(clean_foot_head(book))

# ------------------------------------------------------------------------------
# tok = total number of word tokens

    tok = len(clean_book)

# ------------------------------------------------------------------------------
# typ = number of unique word tokens

    typ = len(set(clean_book)) # remove double

# ------------------------------------------------------------------------------
# hap = number of word tokens occurring only once

    freq = {}
    for word in clean_book:
        # Take {key, value=0 (by default)} and add 1
        freq[word] = freq.get(word, 0) + 1
    count = 0
    for _, value in freq.items():
        count +=1 if (value == 1) else 0
    hap = count

# ------------------------------------------------------------------------------
# ttr = number of unique words tokens divided by number of word tokens

    ttr = typ/tok

# ------------------------------------------------------------------------------
# mwl = mean number of characters per word token

    mean_letters = []
    for word in clean_book:
        letters_in_word = 0
        for _ in word:
            letters_in_word += 1
        mean_letters.append(letters_in_word)
    
    mwl = sum(mean_letters)/len(mean_letters)

# ------------------------------------------------------------------------------
# mwf = number of word token divided by number of unique word tokens

    mwf = tok/typ

# ------------------------------------------------------------------------------

    return({
        "tok" : tok,
        "typ" : typ,
        "hap" : hap,
        "ttr" : ttr,
        "mwl" : mwl,
        "mwf" : mwf   
    })

# ==============================================================================
# 2- Topic modeling
 
def get_topics(book_id):
# Here we build the URL that will retrieve the book using the ID provided by the user.

    book = fetch_book(book_id) # retrieve the book and decode it as text
    clean_book = clean(book) # clean the book
# remove stop words and keep only important words
    stop = set(stopwords.words("english"))
    filtered = [w for w in clean_book if w not in stop]

# ------------------------------------------------------------------------------

# Divide the book into sections of about 1,000 words.
    section_size = 1000
    sections = [
        " ".join(filtered[i:i + section_size])  # Reassemble the tokens into a single text string.
        for i in range(0, len(filtered), section_size)
        if len(filtered[i:i + section_size]) > 100 # Sections with fewer than 100 words are ignored.
    ]

# ------------------------------------------------------------------------------

# Convert each section into a numerical vector
    vectorizer = TfidfVectorizer(max_features=5000, min_df=1)
    tfidf_matrix = vectorizer.fit_transform(sections)

    n_topics = max(2, min(len(sections), 8))
    model = NMF(n_components=n_topics, random_state=42, max_iter=400)
    model.fit(tfidf_matrix)

# ------------------------------------------------------------------------------

 # For each topic, retrieve the 10 most representative words.
    feature_names = vectorizer.get_feature_names_out()
    result = {}
    for idx, component in enumerate(model.components_, start=1):
        top_indices = component.argsort()[-10:][::-1]   # Sort in ascending order and take the last 10.
        result[idx] = [feature_names[i] for i in top_indices]

    return result

# ==============================================================================
# 3- Named Entities Recognition avec spaCy

def get_entities(book_id, limit=1_000_000):
    book = fetch_book(book_id)
    clean_book = clean_foot_head(book)

    nlp = spacy.load("en_core_web_lg")
    nlp.max_length = limit  # limit, for nlp the max is arround 1M, then we stop it before to handle value errors

    # nlp allow to store differents things in doc,
    # text, pos, ents, label_, sents, dep, head, lemma, is_alpha, is_stop, 
    # to conclude: words, entities, phrases, grammar

    characters = set() # remove instantely double
    locations = set()

    for start in range(0, len(clean_book), limit):
        chunk = clean_book[start:start + limit]
        doc = nlp(chunk)

        for ent in doc.ents: # take all entities
            name = ent.text.strip() # remove space if it's provided
            if len(name) < 2: # don't add if the word is less than 2 characters
                continue
            if ent.label_ == 'PERSON': # filter
                characters.add(name)
            elif ent.label_ in ('GPE', 'LOC', 'FAC'): #filters
                # GPE = geo-political entity
                # LOC = location
                # FAC = facility
                locations.add(name)

    characters = list(characters)
    locations = list(locations)

    entities = {
        "characters": characters,
        "locations": locations
    }
    return entities

# ==============================================================================
# 4- Book summarization

def get_summary(book_id):
    cache_file = f"cache_summary_{book_id}.pkl"
# Check if the summary is already cached 
    if os.path.exists(cache_file):
        with open(cache_file, "rb") as f: # Load the cached summary (read in binary mode)
            return pickle.load(f)
    else:
# contruction of URL with ID provided by user
        book = fetch_book(book_id)

# use clean_foot_head to delete header/footer
        book = clean_foot_head(book)

# delete underscores and asterisks
        book = re.sub(r'[_*]', '', book)
# replace smart quotes with standard quotes
        book = re.sub(r'\u201c', '"', book)
        book = re.sub(r'\u201d', '"', book)

# Split the text into phrases using punctuation as delimiters
        raw_phrases = re.split(r'(?<=[.!?])"?\s+(?=[A-Z])', book)

        phrases = []
        for p in raw_phrases:
            p = p.strip()  # delete spaces at the beginning and end 
            p_clean = p.strip('"').strip("'").strip()  # delete quotes

# ignore sentences with abreviations at end 
            if re.search(r'\b(Mr|Mrs|Dr|St|vs|etc|Jr|Sr)\.$', p_clean):
                continue
# ignore sentences with too few characters
            if len(p_clean) < 80 or len(p_clean) > 300:
                continue
# ignore sentences that does not start with capital letter 
            if not p_clean[0].isupper():
                continue
# ignore sentences with too few words 
            if len(p_clean.split()) < 5:
                continue
# ignore dialogs  or citations
            if p.startswith('"') or p.startswith("'"):
                continue
            if p_clean.count('"') >= 1:
                continue
# ignore preamble words
            gutenberg_words = ['gutenberg', 'ebook', 'hart', 'plain text', 'introduction', 'online']
            if any(w in p_clean.lower() for w in gutenberg_words):
                continue

            phrases.append(p_clean) # keep cleaned sentences 

# Stopwords manuels **word to ignore in the summarization process**
        stop = {
            "the","a","an","and","or","but","in","on","at","to","for",
            "of","with","by","from","is","was","are","were","be","been",
            "being","have","has","had","do","does","did","will","would",
            "could","should","may","might","shall","i","me","my","we",
            "our","you","your","he","she","it","its","they","them","their",
            "this","that","these","those","not","no","so","as","if","then",
            "than","too","very","just","about","up","out","into","her"
        }

# cut sentences into words and remove stop words and short words
        def tokenize(phrase):
            words = re.findall(r'[a-zA-Z]+', phrase.lower())  # every word in lower
            return [w for w in words if w not in stop and len(w) > 2]

        tokenized = [tokenize(p) for p in phrases]

# TF measure importance of a word in sentence 
        def tf(word, tokens):
            return tokens.count(word) / len(tokens) if tokens else 0

# IDF
        N = len(tokenized) # total number of sentences in the book
        df = Counter(mot for tokens in tokenized for mot in set(tokens)) # set(tokens) avoid counting the same word multiple times 
        def idf(word):
            return math.log(N / (df[word] + 1))

# Score TF-IDF   TF*IDF 
        def score_phrase(tokens):
            if not tokens:
                return 0
            return sum(tf(mot, tokens) * idf(mot) for mot in set(tokens))

        scores = [(score_phrase(tokenized[i]), i) for i in range(N)]
        top10 = sorted(sorted(scores, reverse=True)[:10], key=lambda x: x[1])
        summary = " ".join(phrases[i] for _, i in top10)

        with open(cache_file, "wb") as f:
            pickle.dump(summary, f)

    return summary

# ==============================================================================
# 5- Books similarity

def get_similar(book_id):
    book_id = int(book_id)
    reference_books = list(dictionnary_of_book.keys())
    recommend = recommendations(book_id, reference_books)

    return recommend

# ==============================================================================

def card(book_id):
    card = {
        "info":     get_info(book_id),
        "lexdiv":   get_lexdiv(book_id),
        "topics":   get_topics(book_id),
        "entities": get_entities(book_id),
        "summary":  get_summary(book_id),
        "similar":  get_similar(book_id)
    }
    return(json.dumps(card, indent=2))
# 6- Book cards
# ==============================================================================
# Special Streamlit:

def get_entities_streamlit(book_id, limit=100_000):
    book = fetch_book(book_id)
    clean_book = clean_foot_head(book)

    nlp = spacy.load("en_core_web_lg")
    nlp.max_length = limit  # limit, for nlp the max is arround 1M, then we stop it before to handle value errors

    # nlp allow to store differents things in doc,
    # text, pos, ents, label_, sents, dep, head, lemma, is_alpha, is_stop, 
    # to conclude: words, entities, phrases, grammar

    characters = set() # remove instantely double
    locations = set()
    condition = False

    for start in range(0, len(clean_book), limit):
        if condition:
            break
        chunk = clean_book[start:start + limit]
        doc = nlp(chunk)

        for ent in doc.ents: # take all entities
            name = ent.text.strip() # remove space if it's provided
            if len(name) < 2: # don't add if the word is less than 2 characters
                continue
            if ent.label_ == 'PERSON' and len(characters) < 20: # filter
                characters.add(name)
                print("added character")
            if ent.label_ in ('GPE', 'LOC', 'FAC') and len(locations) < 20: #filters
                # GPE = geo-political entity
                # LOC = location
                # FAC = facility
                locations.add(name)
                print("added location")
            if len(characters) >= 20 and len(locations) >= 20:
                condition = True
                break

    characters = list(characters)
    locations = list(locations)

    entities = {
        "characters": characters,
        "locations": locations
    }
    return entities

# ==============================================================================
# BONUS

def wordcloud(book_id):
    text = " ".join(clean(clean_foot_head(fetch_book(book_id))))

    stopwords_wordcloud = STOPWORDS

    wc = WordCloud(
        background_color='white',
        stopwords=stopwords_wordcloud,
        height=600,
        width=400
    )
    wc.generate(text)
    return wc

# ==============================================================================
# Differents calls:

# ------------------------------------------------------------------------------
# lexdiv:
if args.lexdiv:
    print(get_lexdiv(args.lexdiv))

# ------------------------------------------------------------------------------
# topic:
if args.topics:
    print(get_topics(args.topics))

# ------------------------------------------------------------------------------
# entities:
if args.entities:
    print(get_entities(args.entities))

# ------------------------------------------------------------------------------
# summarize:
if args.summarize:
    print(get_summary(args.summarize))

# ------------------------------------------------------------------------------
# similar:
if args.similar:
    print(get_similar(args.similar))

# ------------------------------------------------------------------------------
# info:
if args.info:
    print(get_info(args.info)) 

# ------------------------------------------------------------------------------
# card:
if args.card:
    print(card(args.card))

# ==============================================================================
# BONUS
# ------------------------------------------------------------------------------
# wordcloud:
if args.wordcloud:
    book_id = int(args.wordcloud)
    wc = wordcloud(book_id)
    output_dir = "wordclouds"
    os.makedirs(output_dir, exist_ok=True)

    wc.to_file(f"{output_dir}/ID_{book_id}.png")
    print(f"Loaded, Find it here:\n{output_dir}/ID_{book_id}.png")

# ------------------------------------------------------------------------------
# retrieve information and download all books [co-]written by a given author

def load_catalog():
    global CATALOG

    if CATALOG:
        return CATALOG

    with urllib.request.urlopen(CATALOG_URL) as response: # retrieve the catalog and decode it as text
        data = response.read().decode("utf-8", errors="ignore") # ignore errors to avoid problems with some characters in the catalog

    reader = csv.DictReader(data.splitlines())

    for row in reader:
        try:
            book_id = int(row["Text#"])  # convert the ID to an integer, if it fails, we ignore this row
            CATALOG[book_id] = row
        except:
            continue

    return CATALOG

# ------------------------------------------------------------
# Matching author name with catalog name 

def match_author(input_name, catalog_name):
    input_words = set(input_name.lower().replace(",", "").split()) # remove commas and split into words, then put in set to avoid double and for faster search
    catalog_words = set(catalog_name.lower().replace(",", "").split()) # same for catalog name
    return input_words.issubset(catalog_words)

# ------------------------------------------------------------
# search for books by author name and return list of dict with id and title

def get_author_books(author_name):
    catalog = load_catalog()
    results = []

    for book_id, row in catalog.items():
        authors = row.get("Authors", "")

        if match_author(author_name, authors):
            results.append({
                "id": book_id,
                "title": row.get("Title", "Unknown")
            })

    return results

# ------------------------------------------------------------
# download 20 books maximum 
#  Downloads up to 20 books by a given author from Project Gutenberg. Each book is saved as a .txt file in the 'books/' folder
def download_books_by_author(author_name):
    books = get_author_books(author_name)

    total = len(books)

    if total == 0:
        print("No books found.")
        return []

    if total > 20:
        print(f"{author_name} has more than 20 books. Downloading first 20...")
        books = books[:20]
    else:
        print(f"{author_name} has {total} books. Downloading all...")

    os.makedirs("books", exist_ok=True)  # create the folder if it do not exist

    downloaded = []

    for book in books:
        try:
            url = f"https://www.gutenberg.org/cache/epub/{book['id']}/pg{book['id']}.txt"
            with urllib.request.urlopen(url) as response:
                text = response.read().decode("utf-8", errors="ignore")

            safe_title = re.sub(r'[^\w\s-]', '', book["title"]).replace(" ", "_") # remove special characters and replace spaces with underscores for filename

            with open(f"./books/{safe_title}.txt", "w", encoding="utf-8") as f:
                f.write(text)  # save the book in a txt file with the title as name

            downloaded.append(book)

        except:
            continue

    return downloaded

if args.author:
    result = download_books_by_author(args.author)
    print(result)
# ==============================================================================
# retrieve information and download all books related to a given subject

def get_books_by_subject(subject_name):
    catalog = load_catalog()
    results = []

    for book_id, row in catalog.items():
        subjects = row.get("Subjects", "").lower()

        if subject_name.lower() in subjects:
            results.append({
                "id": book_id,
                "title": row.get("Title", "Unknown")
            })

    return results


def download_books_by_subject(subject_name):  # similar to download_books_by_author but with subject instead of author

    books = get_books_by_subject(subject_name)
    total = len(books)  # number of books found with the subject provided by the user

    if total == 0:
        print("No books found.")
        return []

    if total > 20:   # if there is more than 20 books, we download only the first 20, we can not download all because it can be too much and take too much time
        books = books[:20]
    else:
        print(f"Found {total} books in '{subject_name}'. Downloading all")  # if there is less than 20 books, we download all

    folder = f"./books/{subject_name.replace(' ', '_')}"   # create a folder with the subject name, replace spaces with underscores for folder name
    os.makedirs(folder, exist_ok=True)

    downloaded = []

    for book in books:
        try:
            url = f"https://www.gutenberg.org/cache/epub/{book['id']}/pg{book['id']}.txt"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req) as response:  # some books have a user agent restriction, so we add a user agent to the request to avoid 403 error
                text = response.read().decode("utf-8", errors="ignore") # decode the response as text, ignore errors to avoid problems with some characters in the book

            safe_title = re.sub(r'[^\w\s-]', '', book["title"]).replace(" ", "_")  # remove special characters and replace spaces with underscores for filename

            with open(f"{folder}/{safe_title}.txt", "w", encoding="utf-8") as f:
                f.write(text)  # save the book in a txt file with the title as name in the folder with the subject name

            downloaded.append(book)

        except Exception as e:
            continue

    return downloaded


if args.subject:
    result = download_books_by_subject(args.subject)  # download books related to the subject provided by the user and print the result (list of dict with id and title of the downloaded books)
    print(result)
# ==============================================================================
