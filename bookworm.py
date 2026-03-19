import argparse
import urllib.request
import nltk
from nltk.tokenize import word_tokenize

parser = argparse.ArgumentParser()

parser.add_argument("--lexdiv", type=int)

args = parser.parse_args()

# ------------------------------------------------------------------------------
# Cleaning the header, the footer, spaces, tabulations, punctuation,
# Make the text in lower case

def clean(text):
    start_header = "*** START OF THE PROJECT GUTENBERG EBOOK"
    end = "*** END OF THE PROJECT GUTENBERG EBOOK"

    start_header_position = text.find(start_header)
    end_position = text.find(end)

    if start_header_position != -1 and end_position != -1: # return -1 if there is no start or end
        text = text[start_header_position+3:end_position]

    start = "***"
    start_position = text.find(start)
    if start_position != -1:
        book_text = text[start_position+3:]

    book_text = " ".join(book_text.split()) # remove all useless spaces

    list_symbols = []
    symbols =   """
                !"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~
                """
    for elements in symbols:
        list_symbols.append(elements)

    words_in_text = word_tokenize(book_text)

    tokens = [word.lower() for word in words_in_text if word.isalpha()]

    return tokens

# ==============================================================================
# 1- Lexical diversity measurements

if args.lexdiv:
    url = f"https://www.gutenberg.org/cache/epub/{args.lexdiv}/pg{args.lexdiv}.txt"
    with urllib.request.urlopen(url) as response:
        book = response.read().decode('utf-8') # decode to handle specials char
        clean_book = clean(book) # Used our function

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