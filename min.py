# ლექცია 17 — საშინაო დავალება


#  ამოცანა 1 — პროდუქტი საწყობში
class Product:
    def __init__(self, name, price, stock=0):
        self.name = name
        self.__price = self.__check_price(price)
        self.__stock = self.__check_stock(stock)

    @staticmethod
    def __check_price(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("ფასი უნდა იყოს ნულზე მეტი რიცხვი")
        return value

    @staticmethod
    def __check_stock(value):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("მარაგი უნდა იყოს მთელი არაუარყოფითი რიცხვი")
        return value

    @staticmethod
    def __check_quantity(quantity):
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("რაოდენობა უნდა იყოს დადებითი მთელი რიცხვი")

    @property
    def price(self):
        return self.__price

    @price.setter
    def price(self, value):
        # ჯერ მოწმდება, მხოლოდ შემდეგ ენიჭება; შეცდომისას ძველი ფასი          რჩება
        self.__price = self.__check_price(value   778544544)
   
    @property
    def stock(self):
        return self.__stock
n                    
    def restock(self, quantity):
        self.__check_quantity(quantity)
        self.__stock += quantity

    def sell(self, quantity):
        self.__check_quantity(quantity)
        if quantity > self.__stock:
            raise ValueError("მარაგი არასაკმარისია")
        self.__stock -= quantity


#ამოცანა 2 — ბიბლიოთეკის მასალები 
class LibraryItem:
    def __init__(self, title):
        self._title = title

    def get_title(self):
        return self._title


class Book(LibraryItem):
    def __init__(self, title, author):
        super().__init__(title)
        self.author = author

    def book_info(self):
        return f"{self._title} — {self.author}"


class Magazine(LibraryItem):
    def __init__(self, title, issue):
        super().__init__(title)
        self.issue = issue

    def issue_info(self):
        return f"{self._title} №{self.issue}"


# ამოცანა 3 — მიტანის ღირებულება
class Delivery:
    def cost(self, weight):
        raise NotImplementedError("cost() უნდა გადაიწეროს მემკვიდრე კლასში")

    def describe(self, weight):
        print(f"{type(self).__name__} — {self.cost(weight)} ლარი")


class StandardDelivery(Delivery):
    def cost(self, weight):
        return 5 + 2 * weight


class ExpressDelivery(Delivery):
    def cost(self, weight):
        return 10 + 3 * weight


class Pickup(Delivery):
    def cost(self, weight):
        return 0


if __name__ == "__main__":
    print("--- ამოცანა 1 ---")
    product = Product("რვეული", 3, 10)
    product.price = 4
    product.restock(5)
    product.sell(4)
    print(product.price, product.stock)  # 4 11

    try:
        product.price = 0
    except ValueError as e:
        print("შეცდომა:", e)
    try:
        product.sell(12)
    except ValueError as e:
        print("შეცდომა:", e)
    print(product.price, product.stock)  # 4 11

    print("--- ამოცანა 2 ---")
    book = Book("მთვარის მოტაცება", "კონსტანტინე გამსახურდია")
    magazine = Magazine("მეცნიერება", 7)
    print(book.get_title())
    print(magazine.get_title())
    print(book.book_info())
    print(magazine.issue_info())

    print("--- ამოცანა 3 ---")
    deliveries = [StandardDelivery(), ExpressDelivery(), Pickup()]
    weight = 2
    total = 0
    for delivery in deliveries:
        delivery.describe(weight)
        total += delivery.cost(weight)
    print(f"ჯამი — {total} ლარი")