# Demo users. A real company would store hashed passwords in a database.
USERS = {
    "ravi": {"password": "1234", "role": "intern"},
    "meena": {"password": "1234", "role": "employee"},
    "arun": {"password": "1234", "role": "manager"},
}

# Which document levels each role can see
ROLE_LEVELS = {
    "intern": ["public"],
    "employee": ["public", "hr_policy", "it_policy"],
    "manager": ["public", "hr_policy", "it_policy", "finance"],
}


def search_filter(username):
    """Company documents allowed for the role, plus the user's own uploads."""
    levels = ROLE_LEVELS[USERS[username]["role"]]
    return {"$or": [
        {"$and": [{"owner": "company"}, {"level": {"$in": levels}}]},
        {"owner": username},
    ]}
