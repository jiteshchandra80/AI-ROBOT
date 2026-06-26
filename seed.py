import json
from app import create_app, db
from app.models import User, CodingChallenge

def seed_database():
    app = create_app()
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if users already exist
        if User.query.filter_by(email="candidate@coach.ai").first() is None:
            # Create Candidate
            candidate = User(
                name="Jagdish Chandra",
                email="candidate@coach.ai",
                is_admin=False
            )
            candidate.set_password("password")
            db.session.add(candidate)
            
            # Create Admin
            admin = User(
                name="System Administrator",
                email="admin@coach.ai",
                is_admin=True
            )
            admin.set_password("adminpass")
            db.session.add(admin)
            
            print("Users seeded: candidate@coach.ai / password, admin@coach.ai / adminpass")
        else:
            print("Users already seed-checked.")

        # Seed Coding Challenges
        challenges = [
            {
                "title": "Two Sum",
                "description": "Given an array of integers `nums` and an integer `target`, return indices of the two numbers such that they add up to `target`.\nYou may assume that each input would have exactly one solution, and you may not use the same element twice.",
                "difficulty": "Easy",
                "category": "Arrays",
                "starter_code": "def two_sum(nums, target):\n    # Write your solution here\n    return []\n",
                "solution": "def two_sum(nums, target):\n    seen = {}\n    for idx, num in enumerate(nums):\n        diff = target - num\n        if diff in seen:\n            return [seen[diff], idx]\n        seen[num] = idx\n    return []",
                "test_cases": [
                    {"input": {"nums": [2, 7, 11, 15], "target": 9}, "expected": [0, 1]},
                    {"input": {"nums": [3, 2, 4], "target": 6}, "expected": [1, 2]},
                    {"input": {"nums": [3, 3], "target": 6}, "expected": [0, 1]}
                ]
            },
            {
                "title": "Reverse a String",
                "description": "Write a function that takes a string `s` and returns it reversed. For example, 'hello' should return 'olleh'.",
                "difficulty": "Easy",
                "category": "Strings",
                "starter_code": "def reverse_string(s):\n    # Write your solution here\n    return \"\"\n",
                "solution": "def reverse_string(s):\n    return s[::-1]",
                "test_cases": [
                    {"input": {"s": "hello"}, "expected": "olleh"},
                    {"input": {"s": "Antigravity"}, "expected": "ytivargitnA"},
                    {"input": {"s": "a"}, "expected": "a"}
                ]
            },
            {
                "title": "Valid Parentheses",
                "description": "Given a string `s` containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid.\nAn input string is valid if open brackets are closed by the same type of brackets, and brackets are closed in the correct order.",
                "difficulty": "Medium",
                "category": "Stacks",
                "starter_code": "def is_valid_parentheses(s):\n    # Write your solution here\n    return False\n",
                "solution": "def is_valid_parentheses(s):\n    stack = []\n    mapping = {')': '(', '}': '{', ']': '['}\n    for char in s:\n        if char in mapping:\n            top_element = stack.pop() if stack else '#'\n            if mapping[char] != top_element:\n                return False\n        else:\n            stack.append(char)\n    return not stack",
                "test_cases": [
                    {"input": {"s": "()"}, "expected": True},
                    {"input": {"s": "()[]{}"}, "expected": True},
                    {"input": {"s": "(]"}, "expected": False},
                    {"input": {"s": "([)]"}, "expected": False}
                ]
            },
            {
                "title": "Fibonacci Number",
                "description": "Calculate the n-th Fibonacci number. The sequence is defined as F(0) = 0, F(1) = 1, and F(N) = F(N-1) + F(N-2) for N > 1.",
                "difficulty": "Easy",
                "category": "Dynamic Programming",
                "starter_code": "def fib(n):\n    # Write your solution here\n    return 0\n",
                "solution": "def fib(n):\n    if n <= 1:\n        return n\n    a, b = 0, 1\n    for _ in range(2, n + 1):\n        a, b = b, a + b\n    return b",
                "test_cases": [
                    {"input": {"n": 0}, "expected": 0},
                    {"input": {"n": 1}, "expected": 1},
                    {"input": {"n": 4}, "expected": 3},
                    {"input": {"n": 10}, "expected": 55}
                ]
            }
        ]
        
        for c in challenges:
            if CodingChallenge.query.filter_by(title=c['title']).first() is None:
                challenge = CodingChallenge(
                    title=c['title'],
                    description=c['description'],
                    difficulty=c['difficulty'],
                    category=c['category'],
                    starter_code=c['starter_code'],
                    solution=c['solution'],
                    test_cases=c['test_cases']  # Uses properties setter
                )
                db.session.add(challenge)
                print(f"Challenge seeded: {c['title']}")
            else:
                print(f"Challenge already seed-checked: {c['title']}")
                
        db.session.commit()
        print("Database seeded successfully.")

if __name__ == '__main__':
    seed_database()
