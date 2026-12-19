
# Text-Based Quiz Game

questions = [
    {
        "question": "1. Which language is used for AI?",
        "options": ["A. HTML", "B. Python", "C. CSS", "D. SQL"],
        "answer": "B"
    },
    {
        "question": "2. What is the full form of CPU?",
        "options": [
            "A. Central Processing Unit",
            "B. Computer Personal Unit",
            "C. Central Program Utility",
            "D. Control Processing User"
        ],
        "answer": "A"
    },
    {
        "question": "3. Which data structure follows FIFO?",
        "options": [
            "A. Stack",
            "B. Tree",
            "C. Queue",
            "D. Graph"
        ],
        "answer": "C"
    },
    {
        "question": "4. Which symbol is used for comments in Python?",
        "options": ["A. //", "B. #", "C. /* */", "D. <!-- -->"],
        "answer": "B"
    },
    {
        "question": "5. What does RAM stand for?",
        "options": [
            "A. Read Access Memory",
            "B. Random Access Memory",
            "C. Run Access Memory",
            "D. Real Application Memory"
        ],
        "answer": "B"
    }
]

score = 0

print("================================")
print("       TEXT-BASED QUIZ GAME")
print("================================")

name = input("Enter your name: ")

for q in questions:
    print("\n" + q["question"])

    for option in q["options"]:
        print(option)

    answer = input("Enter your answer (A/B/C/D): ").upper()

    if answer == q["answer"]:
        print("Correct Answer!")
        score += 1
    else:
        print("Wrong Answer!")
        print("Correct answer:", q["answer"])

print("\n================================")
print("          QUIZ RESULT")
print("================================")

total = len(questions)
percentage = (score / total) * 100

print("Player Name:", name)
print("Total Questions:", total)
print("Correct Answers:", score)
print("Wrong Answers:", total - score)
print("Final Score:", str(score) + "/" + str(total))
print("Percentage:", percentage, "%")

if percentage >= 80:
    print("Excellent Performance!")
elif percentage >= 50:
    print("Good Performance!")
else:
    print("Keep Practicing!")

print("Thank you for playing!")
