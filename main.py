import json
import os
from dataclasses import asdict, dataclass
from datetime import date, datetime


# 1. dump / load
def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as e:
        print(f"ფაილი {path} დაზიანებულია: {e}")
        return []


def task1():
    students = [
        {"first_name": "ნიკა", "last_name": "ბერიძე", "grades": [90, 85, 88]},
        {"first_name": "ანა", "last_name": "კვარაცხელია", "grades": [100, 95, 98]},
        {"first_name": "გიორგი", "last_name": "მაისურაძე", "grades": [70, 80, 75]},
    ]
    save_json("students.json", students)

    for s in load_json("students.json"):
        grades = s["grades"]
        average = sum(grades) / len(grades) if grades else 0
        print(f"{s['first_name']} {s['last_name']}: {average:.2f}")

    # არარსებული ფაილი
    print(load_json("missing.json"))

    # დაზიანებული ფაილი (JSON შუაში წყდება)
    with open("broken.json", "w", encoding="utf-8") as f:
        f.write('[\n    {\n        "first_name": "ნიკა",\n        "last_name":')
    print(load_json("broken.json"))
    os.remove("broken.json")


#  2. მორგებული Encoder
class CustomSerializer(json.JSONEncoder):
    def default(self, obj):
        # datetime არის date-ის შვილობილი კლასი, ორივეს აქვს isoformat()
        if isinstance(obj, date):
            return obj.isoformat()
        if isinstance(obj, set):
            return sorted(obj)
        return super().default(obj)


def task2():
    data = {
        "created": datetime(2026, 12, 16, 20, 37, 3),
        "birthday": date(1999, 5, 17),
        "tags": {"python", "json", "backend"},
    }
    print(json.dumps(data, cls=CustomSerializer))

    order = {
        "id": 101,
        "created_at": datetime(2026, 12, 16, 20, 37, 3),
        "items": {"milk", "bread", "apple"},
        "total": 12.5,
    }
    with open("orders.json", "w", encoding="utf-8") as f:
        json.dump(order, f, cls=CustomSerializer, ensure_ascii=False, indent=4)


# 3. მორგებული Decoder 
def datetime_hook(dct):
    for key, value in dct.items():
        if key.endswith("_at") and isinstance(value, str):
            dct[key] = datetime.fromisoformat(value)
    return dct


def task3():
    with open("orders.json", encoding="utf-8") as f:
        order = json.load(f, object_hook=datetime_hook)
    print(order)
    print(type(order["created_at"]))


#  4. to_dict / from_dict 
class Car:
    def __init__(self, brand, model, year, price):
        self.brand = brand
        self.model = model
        self.year = year
        self.price = price

    def to_dict(self):
        return {
            "brand": self.brand,
            "model": self.model,
            "year": self.year,
            "price": self.price,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["brand"], data["model"], data["year"], data["price"])

    def __repr__(self):
        return f"Car({self.brand}, {self.model}, {self.year}, {self.price})"


def task4():
    cars = [
        Car("Toyota", "Camry", 2020, 18500.0),
        Car("BMW", "X5", 2022, 52000.0),
    ]
    save_json("cars.json", [car.to_dict() for car in cars])

    with open("cars.json", encoding="utf-8") as f:
        loaded = json.load(f, object_hook=Car.from_dict)
    print(loaded)


#  5. dataclass და asdict 
@dataclass
class Course:
    title: str
    credits: int


@dataclass
class Teacher:
    name: str
    courses: list[Course]


def task5():
    teacher = Teacher(
        "მარიამ ჯავახიშვილი",
        [Course("Python", 6), Course("Databases", 5)],
    )
    text = json.dumps(asdict(teacher), ensure_ascii=False)
    print(text)

    data = json.loads(text)
    restored = Teacher(
        name=data["name"],
        courses=[Course(**c) for c in data["courses"]],
    )
    print(restored)


if __name__ == "__main__":
    for number, task in enumerate((task1, task2, task3, task4, task5), start=1):
        print(f"\n--- ამოცანა {number} ---")
        task()