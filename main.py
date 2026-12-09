#  ამოცანა 1 - წიგნი
class Book:
    def __init__(self, title, author, pages):
        self.title = title
        self.author = author
        self.pages = pages

    def info(self):
        print(f"{self.title} - {self.author} ({self.pages} გვერდი)")


book_1 = Book('ვეფხისტყაოსანი', 'შოთა რუსთაველი', 320)
book_2 = Book('მარტყოფელი', 'ილია ჭავჭავაძე', 120)
book_1.info()
book_2.info()


#  ამოცანა 2 - მართკუთხედი
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)

    def is_square(self):
        return self.width == self.height


rectangle = Rectangle(4, 6)
print(rectangle.area())        # 24
print(rectangle.perimeter())   # 20
print(rectangle.is_square())   # False
print(Rectangle(5, 5).is_square())  # True


#ამოცანა 3 - სტუდენტი
class Student:
    university = 'თბილისის სახელმწიფო უნივერსიტეტი'  # საერთოა ყველა სტუდენტისთვის

    def __init__(self, name):
        self.name = name
        self.grades = []  # თითოეულ სტუდენტს საკუთარი სია აქვს

    def add_grade(self, grade):
        if 0 <= grade <= 100:
            self.grades.append(grade)
        else:
            print("ქულა უნდა იყოს 0-დან 100-მდე!")

    def average(self):
        if len(self.grades) == 0:
            return 0
        return sum(self.grades) / len(self.grades)


student_1 = Student('გიორგი')
student_2 = Student('მარიამი')

student_1.add_grade(90)
student_1.add_grade(80)
student_1.add_grade(100)
student_1.add_grade(150)  # შეტყობინება გამოვა

print(student_1.average())  # 90.0
print(student_2.average())  # 0
print(student_1.grades, student_2.grades)  # [90, 80, 100] []


# ამოცანა 4 - საბანკო ანგარიში
class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        if amount <= 0:
            print("თანხა უნდა იყოს 0-ზე მეტი!")
        else:
            self.balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            print("თანხა უნდა იყოს 0-ზე მეტი!")
        elif amount > self.balance:
            print("არასაკმარისი თანხა!")
        else:
            self.balance -= amount

    def show_balance(self):
        print(f"{self.owner}: {self.balance} ლარი")


account = BankAccount('ნინო', 100)
account.deposit(50)
account.withdraw(500)   # არასაკმარისი თანხა
account.withdraw(70)
account.show_balance()  # ნინო: 80 ლარი