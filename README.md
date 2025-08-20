🧪 Task 4 – Software Testing

This project is part of my Software Testing Internship.
The task focuses on automating test cases for the SauceDemo
 website using PyTest and Selenium with BrowserStack integration.

✅ What I Did

Automated login and shopping cart test cases.

Verified both positive and negative scenarios (valid login, locked-out user error).

Executed tests on multiple browsers (Chrome, Firefox, Edge, Safari) using BrowserStack.

Used parallel execution with pytest-xdist for faster results.

⚙️ Tools & Technologies

Python 3

PyTest

Selenium

BrowserStack (for cross-browser testing)

▶️ How to Run

1 Clone this repository

2 Install dependencies:

pip install -r requirements.txt


3 Set your BrowserStack credentials as environment variables:

setx BROWSERSTACK_USERNAME "your_username"
setx BROWSERSTACK_ACCESS_KEY "your_access_key"


4 Run the tests:

pytest test_softwaretesting4.py -q

📌 Output

All test cases executed successfully.

Verified cross-browser compatibility.
