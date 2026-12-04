from models import Book, Magazine, DVD, Member

book = Book("Python 101", 1, "A. Rao")
magazine = Magazine("Tech Monthly", 2, 42)
dvd = DVD("Inception", 3, 148)

alice = Member("Alice", 101)
bob = Member("Bob", 102, max_items=1)

# 1. Borrowing with error handling
try:
    alice.borrow(book)
    print("Alice borrowed:", book.describe())
    bob.borrow(book)  # should fail: already borrowed
except ValueError as e:
    print("Could not borrow:", e)

# 2. Trigger the borrow-limit error and the not-borrowed error, catching each
try:
    bob.borrow(magazine)
    print("Bob borrowed:", magazine.describe())
    bob.borrow(dvd) # should fail: borrow limit reached
except ValueError as e:
    print("Could not borrow:", e)

try:
    alice.return_item(dvd) # should fail: Alice never borrowed this
except ValueError as e:
    print("Could not return:", e)

print("-" * 30)

# 3. Polymorphism: one loop, no type checks
items = [book, magazine, dvd]
for item in items:
    print(f"{item.describe()} -> late fee for 3 days: Rs {item.late_fee(3)}")

print("-" * 30)

# 4. Class attribute shared by all objects
print("Total items created:", Book.total_items)
