QUESTIONS:

Q1. Why is LibraryItem abstract, and what happens if DVD forgets to write late_fee()?
ANS: 
LibraryItem is abstract because it acts as a generalized template for items and should never be instantiated on its own. If DVD forgets to implement the late_fee() method, Python will throw a TypeError when you try to create a DVD object, ensuring all child classes fulfill the parent's contract.

Q2. What happens when you read item.__available from outside the class, and why do we use is_available() instead?
ANS: 
Attempting to read item.__available from outside the class raises an AttributeError because Python name-mangles attributes starting with double underscores to make them private. We use is_available() to safely read the status without allowing external code to directly modify or overwrite the private state, enforcing encapsulation.

Q3. What is the difference between LibraryItem.total_items and self.title?
ANS:
LibraryItem.total_items is a class attribute shared across all instances, meaning it tracks a single value (the total count) for the entire class. self.title is an instance attribute, meaning every individual object maintains its own unique title independent of the others.

