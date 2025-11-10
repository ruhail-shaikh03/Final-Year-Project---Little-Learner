import random
from openpyxl import Workbook

# Define numbers and animals allowed in the dictionary
numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]  # Minimized 0 use
animals = ["Bird", "Cat", "Cow", "Deer", "Dog", "Elephant", "Goat", "Horse", "Owl", "Zebra"]
operations = ['+', '-']

# Pluralize animal names for answers
def pluralize(animal, count):
    return animal if count == 1 else animal + "s"

# Generate a single math question
def generate_question(difficulty_level):
    # Adjust the maximum number based on the difficulty level
    max_number = min(5 + difficulty_level * 2, 20)  # Expand range as difficulty increases
    num1 = random.randint(1, max_number)
    num2 = random.randint(1, max_number)
    operation = random.choice(operations)

    # Ensure results stay in range (0 to 20)
    if operation == '+':
        while num1 + num2 > 20:
            num1 = random.randint(1, max_number)
            num2 = random.randint(1, max_number)
    elif operation == '-':
        if num1 < num2:  # Avoid negative results
            num1, num2 = num2, num1

    # Occasionally include animals
    if random.random() < 0.5:
        animal = random.choice(animals)
        question = f"If there are {num1} {pluralize(animal, num1)} and {num2} more come, how many are there in total?"
        if operation == '-':
            question = f"If there are {num1} {pluralize(animal, num1)} and {num2} leave, how many are left?"
        answer = f"{eval(f'{num1} {operation} {num2}')} {pluralize(animal, eval(f'{num1} {operation} {num2}'))}"
    else:
        question = f"What is {num1} {operation} {num2}?"
        answer = eval(f"{num1} {operation} {num2}")
    return question, answer

# Generate quizzes and save them to an Excel file
def generate_quizzes_to_excel(num_quizzes=100, questions_per_quiz=10, output_file="quizzes.xlsx"):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Quizzes"
    sheet.append(["Quiz Question", "Answer"])  # Add headers

    for quiz_num in range(1, num_quizzes + 1):
        for question_num in range(1, questions_per_quiz + 1):
            difficulty_level = (quiz_num - 1) // 10 + 1  # Increase difficulty every 10 quizzes
            question, answer = generate_question(difficulty_level)
            sheet.append([question, answer])  # Save question and answer as a row

    workbook.save(output_file)
    print(f"Quizzes generated and saved to {output_file}!")

# Run the script
generate_quizzes_to_excel()
