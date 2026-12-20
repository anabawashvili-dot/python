
import json
import requests
from pydantic import BaseModel, ValidationError

BASE_URL = "https://6b26caf115c95b15f6100a5f.mockapi.io/api/v1"


# 1. Pydantic მოდელები

class BookIn(BaseModel):
    title: str
    author: str
    year: int
    genre: str
    pages: int
    price: float
    in_stock: bool


class Book(BookIn):
    id: str


# JSON ფაილის წაკითხვა

with open("books.json", "r", encoding="utf-8") as file:
    books_data = json.load(file)

print("წიგნების რაოდენობა:", len(books_data))

for i, book in enumerate(books_data[:3], 1):
    print(f"{i}. {book['title']}")

books = []

for i, item in enumerate(books_data, 1):
    try:
        books.append(BookIn.model_validate(item))
    except ValidationError as error:
        print(f"არასწორი ჩანაწერია №{i}")
        print(error)

print(f"ვალიდაცია წარმატებულია: {len(books)} ჩანაწერი")


# 2. BookAPI კლასი

class BookAPI:

    def __init__(self, base_url, timeout=10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def upload_books(self, books):
        uploaded = 0
        failed = 0

        for book in books:
            try:
                response = requests.post(
                    f"{self.base_url}/books",
                    json=book.model_dump(),
                    timeout=self.timeout
                )
                response.raise_for_status()

                new_book = Book.model_validate(response.json())
                uploaded += 1

                print(
                    f"აიტვირთა: {new_book.title} "
                    f"(id={new_book.id})"
                )

            except (
                requests.exceptions.HTTPError,
                requests.exceptions.Timeout,
                requests.exceptions.ConnectionError,
                ValidationError
            ) as error:
                failed += 1
                print(f"შეცდომა: {book.title} - {error}")

        print(f"სულ აიტვირთა: {uploaded}, ვერ აიტვირთა: {failed}")

    # 3. GET — ყველა წიგნი

    def get_books(self):
        response = requests.get(
            f"{self.base_url}/books",
            timeout=self.timeout
        )
        response.raise_for_status()

        return [
            Book.model_validate(item)
            for item in response.json()
        ]

    # ერთი წიგნის მიღება

    def get_book(self, book_id):
        try:
            response = requests.get(
                f"{self.base_url}/books/{book_id}",
                timeout=self.timeout
            )
            response.raise_for_status()

            return Book.model_validate(response.json())

        except requests.exceptions.HTTPError as error:
            print(error)
            return None

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError
        ) as error:
            print(error)
            return None

    # 4. გვერდებად დაყოფა

    def get_books_page(self, page, limit):
        try:
            response = requests.get(
                f"{self.base_url}/books",
                params={"page": page, "limit": limit},
                timeout=self.timeout
            )
            response.raise_for_status()

            return [
                Book.model_validate(item)
                for item in response.json()
            ]

        except requests.exceptions.HTTPError as error:
            print(error)
            return []

    # ჟანრით ძებნა

    def find_by_genre(self, genre):
        try:
            response = requests.get(
                f"{self.base_url}/books",
                params={"genre": genre},
                timeout=self.timeout
            )
            response.raise_for_status()

            return [
                Book.model_validate(item)
                for item in response.json()
            ]

        except requests.exceptions.HTTPError as error:
            print(error)
            return []

    # 5. PUT — წიგნის განახლება

    def update_book(self, book_id, data):
        try:
            response = requests.put(
                f"{self.base_url}/books/{book_id}",
                json=data,
                timeout=self.timeout
            )
            response.raise_for_status()

            return Book.model_validate(response.json())

        except requests.exceptions.HTTPError as error:
            print(error)
            return None

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError
        ) as error:
            print(error)
            return None

        except ValidationError as error:
            print(error)
            return None

    # 6. DELETE — წიგნის წაშლა

    def delete_book(self, book_id):
        try:
            response = requests.delete(
                f"{self.base_url}/books/{book_id}",
                timeout=self.timeout
            )
            response.raise_for_status()

            print(f"წიგნი {book_id} წაიშალა")
            return True

        except requests.exceptions.HTTPError as error:
            print(f"HTTP შეცდომა: {error}")
            return False

        except requests.exceptions.Timeout as error:
            print(f"Timeout შეცდომა: {error}")
            return False

        except requests.exceptions.ConnectionError as error:
            print(f"კავშირის შეცდომა: {error}")
            return False


# API ობიექტის შექმნა

api = BookAPI(BASE_URL)


# 2. წიგნების ატვირთვა — მხოლოდ ერთხელ!
# api.upload_books(books)


# 3. წიგნების წაკითხვა

all_books = api.get_books()

print("\nწიგნების რაოდენობა:", len(all_books))

for book in all_books[:5]:
    print(book.title)

print("\nარსებული წიგნი:")
print(api.get_book(7))

print("\nარარსებული წიგნი:")
print(api.get_book(9999))


# 4. გვერდებად დაყოფა და ძებნა

print("\nპირველი გვერდი:")

for book in api.get_books_page(1, 3):
    print(book.id, book.title)

print("\nFantasy ჟანრი:")

for book in api.find_by_genre("fantasy"):
    print(book.title)


# 5. ერთი წიგნის ფასის შეცვლა

updated = api.update_book(7, {"price": 19.99})
print(updated)

book = api.get_book(7)

if book:
    print("ახალი ფასი:", book.price)


# 20%-იანი ფასდაკლება — მხოლოდ ერთხელ!

discounted = 0

for book in api.get_books():
    if book.year < 1950:
        new_price = round(book.price * 0.8, 2)

        result = api.update_book(
            book.id,
            {"price": new_price}
        )

        if result:
            discounted += 1

print(f"ფასდაკლება გავრცელდა {discounted} წიგნზე")


# 6. წიგნის წაშლა

print(api.delete_book(1))
print(api.get_book(1))
print(api.delete_book(9999))


# მარაგში არმყოფი წიგნების წაშლა

deleted = 0

for book in api.get_books():
    if not book.in_stock:
        if api.delete_book(book.id):
            deleted += 1

print(f"წაიშალა მარაგში არმყოფი წიგნები: {deleted}")


# დარჩენილი წიგნების რაოდენობა

remaining = api.get_books()

print(f"კატალოგში დარჩა: {len(remaining)} წიგნი")


# Timeout-ის შემოწმება

timeout_api = BookAPI(BASE_URL, timeout=0.001)

try:
    timeout_api.get_books()

except requests.exceptions.Timeout as error:
    print("Timeout შემოწმება:", error)

except requests.exceptions.RequestException as error:
    print("მოთხოვნის შეცდომა:", error)
