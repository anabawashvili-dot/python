import csv
import os


# ამოცანა 1 - ჩანაწერების ჟურნალი
def task1_journal():
    filename = "journal.txt"

    while True:
        entry = input("შეიყვანეთ ჩანაწერი (გასასვლელად - exit): ")

        if entry == "exit":
            break

        with open(filename, "a", encoding="utf-8") as file:
            file.write(entry + "\n")



# ამოცანა 2 - პროდუქტების გაფილტვრა ფასის მიხედვით

def task2_filter_products():
    while True:
        value = input("შეიყვანეთ მინიმალური ფასი: ")
        try:
            min_price = float(value)
            break
        except ValueError:
            print("შეცდომა: გთხოვთ, შეიყვანეთ რიცხვი.")

    with open("products.csv", "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames
        products = list(reader)

    # ზღვრის ტოლი ფასი არ ითვლება
    filtered = [p for p in products if float(p["price"]) > min_price]

    with open("filtered_products.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(filtered)

    print(f"ნაპოვნია {len(filtered)} პროდუქტი. შედეგი ჩაწერილია filtered_products.csv-ში.")


# ამოცანა 3 - კონტაქტების წიგნი

CONTACTS_FILE = "contacts.csv"
CONTACT_FIELDS = ["name", "phone", "email"]


def read_contacts():
    if not os.path.exists(CONTACTS_FILE):
        return []
    with open(CONTACTS_FILE, "r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def write_contacts(contacts):
    with open(CONTACTS_FILE, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=CONTACT_FIELDS)
        writer.writeheader()
        writer.writerows(contacts)


def print_contact(contact):
    print(f"სახელი: {contact['name']} | ტელეფონი: {contact['phone']} | "
          f"ელ. ფოსტა: {contact['email']}")


def show_all():
    contacts = read_contacts()
    if not contacts:
        print("კონტაქტები არ არის.")
        return
    for contact in contacts:
        print_contact(contact)


def add_contact():
    name = input("შეიყვანეთ სახელი: ")
    phone = input("შეიყვანეთ ტელეფონის ნომერი: ")
    email = input("შეიყვანეთ ელ. ფოსტა: ")

    contacts = read_contacts()
    contacts.append({"name": name, "phone": phone, "email": email})
    write_contacts(contacts)
    print("კონტაქტი დაემატა.")


def search_contact():
    name = input("შეიყვანეთ სახელი: ")
    found = False
    for contact in read_contacts():
        if contact["name"].lower() == name.lower():
            print_contact(contact)
            found = True
    if not found:
        print("ასეთი კონტაქტი ვერ მოიძებნა.")


def delete_contact():
    name = input("შეიყვანეთ სახელი: ")
    contacts = read_contacts()
    remaining = [c for c in contacts if c["name"].lower() != name.lower()]

    if len(remaining) == len(contacts):
        print("ასეთი კონტაქტი ვერ მოიძებნა.")
    else:
        write_contacts(remaining)
        print("კონტაქტი წაიშალა.")


def task3_contacts():
    while True:
        print("\n1. ყველა კონტაქტის ნახვა")
        print("2. კონტაქტის დამატება")
        print("3. კონტაქტის ძებნა სახელით")
        print("4. კონტაქტის წაშლა")
        print("5. გასვლა")

        choice = input("აირჩიეთ მოქმედება: ")

        if choice == "1":
            show_all()
        elif choice == "2":
            add_contact()
        elif choice == "3":
            search_contact()
        elif choice == "4":
            delete_contact()
        elif choice == "5":
            break
        else:
            print("ასეთი მოქმედება არ არსებობს, სცადეთ თავიდან.")



# მთავარი მენიუ

def main():
    while True:
        print("\n=== აირჩიეთ ამოცანა ===")
        print("1. ჩანაწერების ჟურნალი")
        print("2. პროდუქტების გაფილტვრა")
        print("3. კონტაქტების წიგნი")
        print("0. გასვლა")

        choice = input("ამოცანის ნომერი: ")

        if choice == "1":
            task1_journal()
        elif choice == "2":
            task2_filter_products()
        elif choice == "3":
            task3_contacts()
        elif choice == "0":
            print("ნახვამდის!")
            break
        else:
            print("არასწორი არჩევანი, სცადეთ თავიდან.")


if __name__ == "__main__":
    main()