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

# Make the text in lower case
def clean(text):

    words_in_text = word_tokenize(text)
    tokens = [word.lower() for word in words_in_text if word.isalpha()] # Lowercase if it is a letter

    return tokens