import json
from tempfile import NamedTemporaryFile
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "library.json"

MENU = """
1. Add Book
2. Show All The Free Book
3. Search
4. Loan Book
5. Return Book
6. Save and Exit
7. Reserve Book
"""

def normalize_book(book):
    return{
        "id": book['id'],
        "title": book['title'],
        "author": book['author'],
        "borrower": book.get('borrower'),
        "loan_count": book.get('loan_count', 0),
        "queue": list(book.get('queue') or []),
    }

def load_library():
    try:
        with DATA_FILE.open(encoding='utf-8') as file:
            data = json.load(file)
    except FileNotFoundError:
        return {"next_id": 1, "books": []}
    books = [normalize_book(book) for book in data["books"]]
    next_id = data.get("next_id")
    highest = max((book['id'] for book in books), default=0)
    if not isinstance(next_id, int) or next_id <= highest:
        next_id = highest + 1
    return{"next_id": next_id, "books": books}

def save_library(library):
    temp_path = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf_8", dir=DATA_FILE.parent, delete=False
        ) as file:
            temp_path = Path(file.name)
            json.dump(library, file, ensure_ascii=False, indent=2, allow_nan=False)
            file.write("\n")
        temp_path.replace(DATA_FILE)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)

def read_text(label, error_message):
    while True:
        value = input(f"{label}").strip()
        if value:
            return value
        print(error_message)

def find_by_id(books, value):
    if not(value.isascii() and value.isdigit()):
        return None
    book_id = int(value)
    return next((book for book in books if book['id'] == book_id), None)

def add_book(library):
    title = read_text("Title: ", "Title shouldn't be empty.")
    author = read_text("Author: ", "Author shouldn't be empty.")
    book_id = library['next_id']
    library['books'].append(
        {
            "id": book_id,
            "title": title,
            "author": author,
            "borrower": None,
            "loan_count": 0,
            "queue": []
        }
    )
    library['next_id'] += 1
    print(f"Book with ID {book_id} Added!")

def display_books(books, empty_message):
    if not books:
        print(empty_message)
        return
    for book in sorted(books, key=lambda item: item['id']):
        borrower = book["borrower"] if book["borrower"] is not None else "-"
        queue = ",".join(book['queue']) if book['queue'] else "-"
        print(
            f"ID: {book['id']} | title: {book['title']} | "
            f"author: {book['author']} | borrower: {borrower} | "
            f"loan count: {book['loan_count']} | queue: {queue}"
        )

def display_free_books(books):
    free = [b for b in books if b['borrower'] is None and not b['queue']]
    if not free:
        print("There is no free Book.")
        return
    for book in sorted(free, key=lambda item: item['id']):
        print(
            f"ID: {book['id']} | title: {book['title']} | "
            f"author: {book['author']} | loan count: {book['loan_count']}"
        )

def search_books(books):
    query = input("ID or part of Title/Author: ").strip()
    matches = []
    if query:
        by_id = find_by_id(books, query)
        if by_id is not None:
            matches = [by_id]
        else:
            query = query.casefold()
            matches = [b for b in books if query in b['title'].casefold() or query in b['author'].casefold()]
    display_books(matches, "No book has been found!")

def lend_book(books):
    book = find_by_id(books, input("Book ID: ").strip())
    if book is None:
        print("Invalid Id or There is no book with this ID.")
        return
    if book['borrower'] is not None:
        print("This Book is already borrowed!")
        return
    name = read_text("Name of Borrower: ", "Name shouldn't be empty.")
    if book['queue'] and name != book['queue'][0]:
        print("It's not your turn. this book will only be give to the first person in the queue!!!")
        return
    book['borrower'] = name
    book['loan_count'] += 1
    if book['queue']:
        book['queue'].pop(0)
    print("Loan Added!")

def return_book(books):
    book = find_by_id(books, input("Book ID: ").strip())
    if book is None:
        print("Invalid Id or There is no book with this ID.")
        return
    if book['borrower'] is None:
        print("This Book is already Available!")
        return
    book['borrower'] = None
    print("Returned Accepted!")
    
def reserve_book(books):
    book = find_by_id(books, input("Book ID: ").strip())
    if book is None:
        print("Invalid Id or There is no book with this ID.")
        return
    if book['borrower'] is None:
        print("This Book hasn't borrowed yet! And doesn't need to be reserved!")
        return
    name = read_text("Name of Reserver: ", "Name shouldn't be empty.")
    if name == book['borrower']:
        print("You are already the reserver of this book.")
        return
    if name in book['queue']:
        print("You are in the reservation queue.")
        return
    book['queue'].append(name)
    print("Reservation Added!")

def main():
    try:
        library = load_library()
    except(OSError, KeyError, TypeError, ValueError) as error:
        print(f"Couldn't read the library file: {error}")
        return

    books = library['books']
    while True:
        print(MENU)
        choice = input("Options: ").strip()
        if choice == "1":
            add_book(library)
        elif choice == "2":
            display_free_books(books)
        elif choice == "3":
            search_books(books)
        elif choice == "4":
            lend_book(books)
        elif choice == "5":
            return_book(books)
        elif choice == "6":
            try:
                save_library(library)
            except (OSError, ValueError) as error:
                print(f"Couldn't save the library: {error}")
                continue
            print("Library Saved! Goodbye!")
            return
        elif choice == "7":
            reserve_book(books)
        else:
            print("Invalid option. Enter a number between 1 to 7:")

if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\n The program closed without saving the new updates!")