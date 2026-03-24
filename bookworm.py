import argparse
import urllib.request
import nltk
import re
import os
import pickle
import math
from nltk.tokenize import word_tokenize

from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import NMF
from collections import Counter

parser = argparse.ArgumentParser()

parser.add_argument("--lexdiv", type=int)
parser.add_argument("--topics", type=int)
parser.add_argument("--summarize", type=int)

args = parser.parse_args()

# ------------------------------------------------------------------------------
# Cleaning the header, the footer, spaces, tabulations

def clean_foot_head(text):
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

    book_text = " ".join(book_text.split()) # remove all useless spaces
    return book_text

# Make the text in lower case, punctuation
def clean(text):

    words_in_text = word_tokenize(text)
    tokens = [word.lower() for word in words_in_text if word.isalpha()] # Lowercase if it is a letter

    return tokens

# ==============================================================================
# 1- Lexical diversity measurements

if args.lexdiv:
    url = f"https://www.gutenberg.org/cache/epub/{args.lexdiv}/pg{args.lexdiv}.txt"
    with urllib.request.urlopen(url) as response:
        book = response.read().decode('utf-8') # decode to handle specials char
        without_head_foot = clean_foot_head(book) # Used our function
        clean_book = clean(without_head_foot)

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
    for key, value in freq.items():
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
        for letters in word:
            letters_in_word += 1
        mean_letters.append(letters_in_word)
    
    mwl = sum(mean_letters)/len(mean_letters)

# ------------------------------------------------------------------------------
# mwf = number of word token divided by number of unique word tokens

    mwf = tok/typ

# ------------------------------------------------------------------------------

    print({
        "tok" : tok,
        "typ" : typ,
        "hap" : hap,
        "ttr" : ttr,
        "mwl" : mwl,
        "mwf" : mwf   
    })
# ==============================================================================
# 2- Topic modeling
 
if args.topics:
# Here we build the URL that will retrieve the book using the ID provided by the user.
    url = f"https://www.gutenberg.org/cache/epub/{args.topics}/pg{args.topics}.txt"
    with urllib.request.urlopen(url) as response:
        book = response.read().decode('utf-8') # retrieve the book and decode it as text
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
    min_df = 1
    max_df = max(2, len(sections))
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

    print(result)
# ==============================================================================
# 4- Book summarization

if args.summarize:
    cache_file = f"cache_summary_{args.summarize}.pkl"
# Check if the summary is already cached 
    if os.path.exists(cache_file):
        with open(cache_file, "rb") as f: # Load the cached summary (read in binary mode)
            summary = pickle.load(f)
    else:
# contruction of URL with ID provided by user
        url = f"https://www.gutenberg.org/cache/epub/{args.summarize}/pg{args.summarize}.txt"
        with urllib.request.urlopen(url) as response:
            book = response.read().decode("utf-8")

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
        top5 = sorted(sorted(scores, reverse=True)[:5], key=lambda x: x[1])
        summary = " ".join(phrases[i] for _, i in top5)

        with open(cache_file, "wb") as f:
            pickle.dump(summary, f)

    print(summary)