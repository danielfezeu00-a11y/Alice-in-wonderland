import streamlit as st
from bookworm import recommendations, get_lexdiv, get_entities_streamlit, get_info, wordcloud, get_author_books, dictionnary_of_book

st.title("📖 Book NLP Explorer")

# Choix de la fonctionnalité
option = st.selectbox(
    "Choose a feature",
    ["Lexical Diversity", "Entities", "Recommendations", "More Informations", "Word Cloud", "Search books from author name"]
)

book_id = st.text_input("Enter a book ID")

# ==============================================================================
# LEXDIV
if option == "Lexical Diversity":
    if st.button("Compute"):
        try:
            book_id = int(book_id)

            lexdiv = get_lexdiv(book_id)
            tok = lexdiv["tok"]
            typ = lexdiv["typ"]
            hap = lexdiv["hap"]
            ttr = round(lexdiv["ttr"],3)*100
            mwl = lexdiv["mwl"]
            mwf = lexdiv["mwf"]

            st.write("Number of words in this book:", tok)
            st.write("Number of unique words in this book:", typ)
            st.write("Percentage of unique words:", ttr, " %")

        except:
            st.error("You must put an integer number")
# ==============================================================================
# ENTITIES
elif option == "Entities":
    if st.button("Extract entities"):
        try:
            book_id = int(book_id)

            entities = get_entities_streamlit(book_id)

            characters = entities["characters"][:20]
            locations = entities["locations"][:20]

            if len(characters) != 0:
                if len(characters) == 1:
                    st.write(f"- {characters}")
                else:
                    with st.expander(f"{len(characters)} characters"):
                        for name in characters:
                            st.write(f"- {name}")
            else:
                st.write("No character detected in the book")

            if len(locations) != 0:
                if len(locations) == 1:
                    st.write(f"- {locations}")
                else:
                    with st.expander(f"{len(locations)} locations"):
                        for loc in locations:
                            st.write(f"- {loc}")
            else:
                st.write("No location detected in the book")

        except:
            st.error("Error processing book")

# ==============================================================================
# RECOMMENDATIONS

elif option == "Recommendations":
    based_on = ["Alice's Adventures in Wonderland",
                "Through the Looking-Glass",
                "Peter Pan Children",
                "The Wonderful Wizard of Oz",
                "The Secret Garden",
                "Treasure Island",
                "The Jungle Book",
                "The Return of Sherlock Holmes",
                "The Memoirs of Sherlock Holmes",
                "The Mysterious Affair at Styles",
                "The Adventures of Sherlock Holmes",
                "Poirot Investigates",
                "The murder of Roger Ackroyd",
                "The Big Four",
                "The Time Machine",
                "The War of the Worlds",
                "Frankenstein; Or, The Modern Prometheus",
                "The island of Doctor Moreau",
                "Twenty Thousand Leagues under the Sea",
                "Dracula",
                "The call of Cthulhu"]
    
    if st.button("Get recommendations"):
        try:
            book_id = int(book_id)
            reference_books = list(dictionnary_of_book.keys())
            recs = recommendations(book_id, reference_books)
            with st.expander("Recommended books:"):
                for book in recs:
                    st.write("-", book)
            with st.expander("Recommendations based on this list of book:"):
                for book in based_on:
                    st.write(f"- {book}")


        except:
            st.error("Invalid book ID")
# ==============================================================================
# INFO

elif option == "More Informations":
    if st.button("Get informations"):
        book_id = int(book_id)
        infos = get_info(book_id)
        authors = infos["authors"]
        bookshelves = infos["bookshelves"]

        st.subheader(f"Author of this book:\n - {authors}")
        if bookshelves:
            with st.expander("Bookshelves of your selection:"):
                for b in bookshelves:
                    st.write(f"- {b}")
        else:
            st.write("No bookshelves known")

# ==============================================================================
# WORDCLOUD

elif option == "Word Cloud":
    if st.button("Display word cloud"):
        book_id = int(book_id)
        wc = wordcloud(book_id)
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            st.image(wc.to_array())


# ==============================================================================
# 20 BOOKS FROM SAME AUTHOR

elif option == "Search books from author name":
    if st.button("Get books:"):
        author_name = book_id
        author_name = str(author_name)
        twenty_books = get_author_books(author_name)[:20]

        if twenty_books:
            with st.expander(f"{len(twenty_books)} books from {author_name}:"):
                for b in twenty_books:
                    st.write(f"- {b["title"]}")
        else:
            st.write(f"No books found for {author_name}")