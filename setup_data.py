import sqlite3
from rag_core import add_document

DOCS = [
    ("company_overview.txt", "public",
     "NovaTech Solutions is a software company founded in 2015 in Chennai. "
     "Office timings are 9:30 AM to 6:30 PM, Monday to Friday."),
    ("holiday_list.txt", "public",
     "Holiday list: Pongal, Republic Day, Independence Day, Deepavali and Christmas."),
    ("leave_policy.txt", "hr_policy",
     "Leave Policy. Casual leave: 12 days per year. Sick leave: 8 days per year. "
     "A medical certificate is needed for more than 2 days."),
    ("wfh_policy.txt", "hr_policy",
     "Work From Home Policy. Employees can work from home 2 days per week with manager approval."),
    ("it_policy.txt", "it_policy",
     "IT Policy. Passwords must be changed every 90 days. Request a new laptop through an IT ticket."),
    ("salary_bands.txt", "finance",
     "Salary bands. Level 1: 3 to 5 lakh. Level 2: 5 to 8 lakh. Level 3: 8 to 12 lakh."),
]

for name, level, text in DOCS:
    add_document(text, name, {"level": level, "owner": "company"})

con = sqlite3.connect("company.db")
con.execute("DROP TABLE IF EXISTS employees")
con.execute("CREATE TABLE employees (username TEXT, name TEXT, role TEXT, "
            "casual_leave_left INTEGER, sick_leave_left INTEGER, manager TEXT)")
con.executemany("INSERT INTO employees VALUES (?,?,?,?,?,?)", [
    ("ravi", "Ravi", "intern", 2, 1, "Meena"),
    ("meena", "Meena", "employee", 5, 6, "Arun"),
    ("arun", "Arun", "manager", 10, 8, "Director"),
])
con.commit()
con.close()
print("Setup done: documents and employee records are ready.")
