ASSIGNMENTS = {
    "count_vowels": {
        "id": "count_vowels",
        "title": "1. Count Vowels",
        "prompt": "Write a function `count_vowels(text)` that returns the total number of English vowels (a, e, i, o, u, both uppercase and lowercase) in a given string.",
        "starter_code": "def count_vowels(text):\n    count = 0\n    for ch in text:\n        if ch in 'aeiou':\n            count += 1\n    return count\n",
        "reference_solution": "def count_vowels(text):\n    return sum(1 for ch in text.lower() if ch in 'aeiou')",
        "rubric": [
            "R1: Iterates through all characters in `text`.",
            "R2: Handles both lowercase and uppercase vowels.",
            "R3: Returns an integer count (returns 0 for empty strings or strings with no vowels).",
            "R4: Does not crash on non-alphabetic characters (spaces, digits, punctuation)."
        ],
        "public_tests": [
            "assert count_vowels('hello') == 2",
            "assert count_vowels('AEIOU') == 5",
            "assert count_vowels('rhythm') == 0"
        ],
        "hidden_tests": [
            "assert count_vowels('') == 0",
            "assert count_vowels('Pyth0n 3.11!') == 1"
        ]
    },
    "filter_even_positive": {
        "id": "filter_even_positive",
        "title": "2. Filter Even Positive Numbers",
        "prompt": "Write a function `filter_even_positive(nums)` that takes a list of integers and returns a new list containing only numbers strictly greater than 0 and even, preserving original order.",
        "starter_code": "def filter_even_positive(nums):\n    res = []\n    for n in nums:\n        if n >= 0 and n % 2 == 0:\n            res.append(n)\n    return res\n",
        "reference_solution": "def filter_even_positive(nums):\n    return [n for n in nums if n > 0 and n % 2 == 0]",
        "rubric": [
            "R1: Excludes zero (0) and negative even numbers (e.g., -2, -4).",
            "R2: Excludes odd positive numbers.",
            "R3: Returns a new list without mutating the input list during iteration.",
            "R4: Returns [] when no elements match or input is empty."
        ],
        "public_tests": [
            "assert filter_even_positive([1, 2, 3, 4]) == [2, 4]",
            "assert filter_even_positive([-4, -2, 0, 2, 5]) == [2]",
            "assert filter_even_positive([1, 3, 5]) == []"
        ],
        "hidden_tests": [
            "assert filter_even_positive([]) == []",
            "assert filter_even_positive([0, -6, 8, 10]) == [8, 10]"
        ]
    },
    "first_unique_word": {
        "id": "first_unique_word",
        "title": "3. First Unique Word",
        "prompt": "Write a function `first_unique_word(sentence)` that returns the first word (case-insensitive, returned in lowercase) appearing only once in a space-separated sentence, or `None` if none exists.",
        "starter_code": "def first_unique_word(sentence):\n    words = sentence.split()\n    for w in words:\n        if words.count(w) == 1:\n            return w\n    return None\n",
        "reference_solution": "def first_unique_word(sentence):\n    words = sentence.lower().split()\n    for w in words:\n        if words.count(w) == 1:\n            return w\n    return None",
        "rubric": [
            "R1: Normalizes case so 'Apple' and 'apple' count as the same word.",
            "R2: Accurately counts word frequencies across the entire sentence before selecting.",
            "R3: Preserves left-to-right order to return the first unique word.",
            "R4: Returns None (not 'None' or '') if all words repeat or input is empty."
        ],
        "public_tests": [
            "assert first_unique_word('the cat and the dog') == 'cat'",
            "assert first_unique_word('Apple apple Banana') == 'banana'",
            "assert first_unique_word('go go') is None"
        ],
        "hidden_tests": [
            "assert first_unique_word('') is None",
            "assert first_unique_word('a b c a b') == 'c'"
        ]
    }
} 