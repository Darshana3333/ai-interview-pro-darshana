from textblob import TextBlob

def evaluate_answer(question: str, answer: str) -> dict:
    """
    Evaluates the interview answer using basic NLP and heuristics.
    Provides detailed feedback across 6 specific areas.
    """
    answer_clean = answer.strip()
    word_count = len(answer_clean.split())
    blob = TextBlob(answer_clean)
    sentiment_score = blob.sentiment.polarity
    
    # 1. Scoring Logic (0-100)
    # Penalize very short answers, reward detail and positive/professional tone
    base_score = 40
    if word_count > 50: base_score += 30
    elif word_count > 20: base_score += 15
    
    if sentiment_score > 0.1: base_score += 10
    elif sentiment_score < -0.2: base_score -= 10
    
    # Contextual check (simplified: check for keywords from question in answer)
    q_words = set(question.lower().split())
    a_words = set(answer_clean.lower().split())
    overlap = len(q_words.intersection(a_words))
    if overlap > 2: base_score += 15
    
    final_score = min(max(int(base_score), 5), 100)

    # 2. Specific Mistakes
    mistakes = []
    if word_count < 15:
        mistakes.append("The response is too brief to demonstrate competence.")
    if sentiment_score < -0.3:
        mistakes.append("The tone appears slightly negative or frustrated.")
    if overlap < 1:
        mistakes.append("The answer doesn't seem to directly address the keywords in the question.")
    if not mistakes:
        mistakes.append("No major structural mistakes found, but keep refining the delivery.")

    # 3. Areas for Improvement
    improvements = []
    if word_count < 40:
        improvements.append("Elaborate more on the 'Action' and 'Result' parts of your story.")
    if sentiment_score < 0.1:
        improvements.append("Try to use more proactive and positive language (e.g., 'collaborated', 'achieved', 'resolved').")
    if overlap < 3:
        improvements.append("Ensure you pivot back to the core project or skill mentioned in the question.")
    if not improvements:
        improvements.append("Incorporate more quantifiable metrics (percentages, dollar amounts, time saved).")

    # 4. Ideal Approach (Question-Specific)
    ideal_approach = "Use the STAR method: describe the Situation, the Task you faced, the specific Action you took, and the Result achieved."
    if "debug" in question.lower() or "technical" in question.lower():
        ideal_approach = "Focus on your systematic troubleshooting process: how you isolated the bug, what tools you used (logs, debuggers), and the permanent fix implemented."
    elif "strength" in question.lower() or "weakness" in question.lower():
        ideal_approach = "Be honest but professional. For weaknesses, always explain the steps you are currently taking to improve."
    elif "team" in question.lower() or "conflict" in question.lower():
        ideal_approach = "Emphasize collaboration, active listening, and how you reached a resolution that benefited the project goal."

    # 5. Why it Matters
    why_matters = "Employers ask this to gauge your communication skills and behavioral fit."
    if "debug" in question.lower() or "production" in question.lower():
        why_matters = "This tests your technical resilience and how you handle high-pressure situations that impact users."
    elif "resume" in question.lower() or any(k in question.lower() for k in ["python", "javascript", "react", "sql"]):
        why_matters = "This validates the depth of the technical claims on your resume through real-world application."

    # 6. Next Steps
    next_steps = [
        "Record yourself answering this and listen for 'ums' and 'likes'.",
        "Draft a 30-second summary of this specific experience.",
        "Practice with a timer to ensure your answer stays between 1-2 minutes."
    ]

    # Overall Summary Feedback
    if final_score >= 80:
        feedback = "Excellent! You provided a detailed and professional response."
    elif final_score >= 50:
        feedback = "Building a good foundation. Focus on adding more specific details."
    else:
        feedback = "Needs more work. Ensure you are fully answering the prompt with specific examples."

    return {
        "score": final_score,
        "feedback": feedback,
        "sentiment": "positive" if sentiment_score > 0 else "neutral",
        "mistakes": mistakes,
        "correct_solutions": [ideal_approach], # Using this for 'Ideal Approach'
        "explanations": [why_matters], # Using this for 'Why it Matters'
        "improvement_suggestions": improvements,
        "next_steps": next_steps
    }

def generate_resume_questions(resume_text: str) -> list:
    """
    Simulated AI analyzing resume for deep interview questions.
    """
    text_lower = resume_text.lower()
    questions = []
    
    mapping = {
        "python": "I noticed your Python background. How do you approach designing scalable microservices or handling concurrently in data-intensive applications?",
        "javascript": "Regarding your JavaScript expertise, can you discuss how you optimize rendering performance in complex state-heavy frontend applications?",
        "sql": "You have database experience. How do you handle database migrations in a production environment with zero downtime?",
        "react": "Since you use React, can you explain your preference for different state management patterns (e.g., Context API vs Redux) and when to use them?",
        "lead": "I see leadership on your resume. Describe a time you had to make a difficult technical decision that the team disagreed with.",
        "machine learning": "With your AI/ML background, how do you deal with data drift and maintain model accuracy over time in production?",
        "docker": "You mentioned Docker. How do you optimize container images for both security and build speed in CI/CD pipelines?",
        "cloud": "Regarding cloud services, describe a complex infrastructure-as-code setup you've implemented or managed."
    }
    
    for key, q in mapping.items():
        if key in text_lower:
            questions.append(q)
            
    # Generic fallbacks
    generic_questions = [
        "Can you walk me through the most technically challenging project on your resume and your specific role in it?",
        "How do you keep your skills updated and which recent technology from your resume are you most excited about?",
        "Looking at your career progression, what's been the most significant learning curve you've faced?",
        "Describe a time you had to debug a critical production issue. What was your process?",
        "How do you ensure code quality and maintainability in a fast-paced development environment?"
    ]
    
    import random
    random.shuffle(generic_questions)
    
    target_count = 5
    needed = target_count - len(questions)
    if needed > 0:
        questions.extend(generic_questions[:needed])
        
    return questions[:target_count]

APTITUDE_TOPICS = {
    "Quantitative Aptitude": [
        {
            "question": "If a person sells an item for $120 making a 20% profit, what was the cost price?",
            "options": ["$80", "$90", "$100", "$110"],
            "answer": "$100",
            "explanation": "Profit = 20%. Selling Price = Cost Price + 20% of Cost Price. 120 = 1.2 * CP. CP = 120 / 1.2 = 100."
        },
        {
            "question": "What is the average of first five prime numbers?",
            "options": ["5.0", "5.6", "6.2", "5.4"],
            "answer": "5.6",
            "explanation": "First five prime numbers are 2, 3, 5, 7, 11. Sum = 28. Average = 28 / 5 = 5.6."
        },
        {
            "question": "A train 150m long is running at 54 km/hr. How much time will it take to cross a platform 250m long?",
            "options": ["20.5 sec", "26.6 sec", "30.0 sec", "25.5 sec"],
            "answer": "26.6 sec",
            "explanation": "Total distance = 150 + 250 = 400m. Speed = 54 * 5/18 = 15 m/s. Time = 400 / 15 = 26.6 seconds."
        },
        {
            "question": "The ratio of ages of A and B is 3:4. After 5 years, the ratio becomes 4:5. What is the current age of A?",
            "options": ["10", "15", "20", "25"],
            "answer": "15",
            "explanation": "Let ages be 3x and 4x. (3x+5)/(4x+5) = 4/5. 15x + 25 = 16x + 20. x = 5. A's age = 3 * 5 = 15."
        },
        {
            "question": "Find the simple interest on $5000 at 10% per annum for 3 years.",
            "options": ["$1000", "$1200", "$1500", "$1800"],
            "answer": "$1500",
            "explanation": "SI = (P * R * T) / 100 = (5000 * 10 * 3) / 100 = 1500."
        },
        {
            "question": "A work can be completed by 10 men in 15 days. How many days will 15 men take to complete the same work?",
            "options": ["8", "10", "12", "14"],
            "answer": "10",
            "explanation": "Total work = 10 * 15 = 150 man-days. Days for 15 men = 150 / 15 = 10 days."
        },
        {
            "question": "What is 25% of 25% of 400?",
            "options": ["20", "25", "40", "10"],
            "answer": "25",
            "explanation": "25% of 400 = 100. 25% of 100 = 25."
        },
        {
            "question": "The HCF of two numbers is 12 and their LCM is 72. If one number is 24, what is the other number?",
            "options": ["30", "36", "42", "48"],
            "answer": "36",
            "explanation": "HCF * LCM = Product of numbers. 12 * 72 = 24 * x. 864 = 24x. x = 36."
        },
        {
            "question": "A circle has a radius of 7cm. What is its approximate area? (Use Pi = 22/7)",
            "options": ["154 sq cm", "44 sq cm", "144 sq cm", "164 sq cm"],
            "answer": "154 sq cm",
            "explanation": "Area = Pi * r^2 = (22/7) * 7 * 7 = 154."
        },
        {
            "question": "Solve for x: 3x + 7 = 22.",
            "options": ["3", "4", "5", "6"],
            "answer": "5",
            "explanation": "3x = 22 - 7 = 15. x = 15 / 3 = 5."
        }
    ],
    "Logical Reasoning": [
        {
            "question": "Odometer is to mileage as compass is to:",
            "options": ["Speed", "Direction", "Hiking", "Needle"],
            "answer": "Direction",
            "explanation": "Odometer measures mileage; compass indicates direction."
        },
        {
            "question": "Marathon is to race as hibernation is to:",
            "options": ["Winter", "Bear", "Sleep", "Dream"],
            "answer": "Sleep",
            "explanation": "Marathon is a long duration race; hibernation is a long duration sleep."
        },
        {
            "question": "Window is to pane as book is to:",
            "options": ["Novel", "Glass", "Page", "Cover"],
            "answer": "Page",
            "explanation": "A window is made of panes; a book is made of pages."
        },
        {
            "question": "Cup is to coffee as bowl is to:",
            "options": ["Dish", "Soup", "Spoon", "Food"],
            "answer": "Soup",
            "explanation": "Coffee is served in a cup; soup is served in a bowl."
        },
        {
            "question": "Yard is to inch as quart is to:",
            "options": ["Gallon", "Ounce", "Milk", "Liquid"],
            "answer": "Ounce",
            "explanation": "Yard and inch are units of length; quart and ounce are units of liquid volume."
        },
        {
            "question": "Optimist is to cheerful as pessimist is to:",
            "options": ["Gloomy", "Mean", "Petty", "Helpful"],
            "answer": "Gloomy",
            "explanation": "An optimist is typically cheerful; a pessimist is typically gloomy."
        },
        {
            "question": "Reptile is to lizard as flower is to:",
            "options": ["Petal", "Stem", "Daisy", "Alligator"],
            "answer": "Daisy",
            "explanation": "A lizard is a type of reptile; a daisy is a type of flower."
        },
        {
            "question": "Play is to actor as concert is to:",
            "options": ["Symphony", "Musician", "Piano", "Percussion"],
            "answer": "Musician",
            "explanation": "An actor performs in a play; a musician performs in a concert."
        },
        {
            "question": "Sponge is to porous as rubber is to:",
            "options": ["Massive", "Solid", "Elastic", "Inflexible"],
            "answer": "Elastic",
            "explanation": "Porous is a characteristic of a sponge; elastic is a characteristic of rubber."
        },
        {
            "question": "Careful is to cautious as boastful is to:",
            "options": ["Arrogant", "Humble", "Joyful", "Suspicious"],
            "answer": "Arrogant",
            "explanation": "Careful and cautious are synonyms; boastful and arrogant are synonyms."
        }
    ],
    "Verbal Ability": [
        {
            "question": "Choose the word which is most nearly same in meaning: ABANDON",
            "options": ["Leave", "Stay", "Hold", "Keep"],
            "answer": "Leave",
            "explanation": "Abandon means to desert or leave behind."
        },
        {
            "question": "Choose the word which is most nearly same in meaning: ADVERSITY",
            "options": ["Happiness", "Misfortune", "Success", "Prosperity"],
            "answer": "Misfortune",
            "explanation": "Adversity refers to difficult or unpleasant situations (misfortune)."
        },
        {
            "question": "Choose the word which is opposite in meaning: ENORMOUS",
            "options": ["Huge", "Tiny", "Large", "Vast"],
            "answer": "Tiny",
            "explanation": "Enormous means huge; Tiny is the opposite."
        },
        {
            "question": "Choose the word which is opposite in meaning: ARTIFICIAL",
            "options": ["Natural", "Fake", "Red", "Plastic"],
            "answer": "Natural",
            "explanation": "Artificial means man-made; Natural is the opposite."
        },
        {
            "question": "Identify the correct spelling:",
            "options": ["Committee", "Comittee", "Commitee", "Comitee"],
            "answer": "Committee",
            "explanation": "Correct spelling is C-O-M-M-I-T-T-E-E."
        },
        {
            "question": "Identify the correct spelling:",
            "options": ["Maintenance", "Maintainance", "Maintenence", "Maintenance"],
            "answer": "Maintenance",
            "explanation": "Correct spelling is M-A-I-N-T-E-N-A-N-C-E."
        },
        {
            "question": "Fill in the blank: The boy was cured ____ typhoid.",
            "options": ["from", "of", "with", "by"],
            "answer": "of",
            "explanation": "The standard preposition after 'cured' is 'of'."
        },
        {
            "question": "Fill in the blank: It is our duty to get ____ the truth.",
            "options": ["at", "to", "over", "into"],
            "answer": "at",
            "explanation": "To 'get at' something means to discover or understand the truth."
        },
        {
            "question": "Sentence Correction: Each of the students ____ responsible for the project.",
            "options": ["is", "are", "was", "were"],
            "answer": "is",
            "explanation": "'Each' is singular and requires a singular verb 'is'."
        },
        {
            "question": "Sentence Correction: Neither he nor I ____ going to the party.",
            "options": ["is", "am", "are", "were"],
            "answer": "am",
            "explanation": "When using 'neither-nor' with different pronouns, the verb agrees with the closer one ('I' takes 'am')."
        }
    ],
    "Data Interpretation": [
        {
            "question": "In a bar chart, if the height of a bar represents 100 units, what do three such bars represent?",
            "options": ["100 units", "200 units", "300 units", "400 units"],
            "answer": "300 units",
            "explanation": "3 bars * 100 units/bar = 300 units."
        },
        {
            "question": "If a pie chart shows 25% for Rent, what is the central angle in degrees?",
            "options": ["45", "90", "120", "180"],
            "answer": "90",
            "explanation": "25% of 360 degrees = 0.25 * 360 = 90 degrees."
        },
        {
            "question": "Interpret: If a line graph shows a steady climb from 2010 to 2015, what does this indicate about the trend?",
            "options": ["Increase", "Decrease", "No Change", "Fluctuating"],
            "answer": "Increase",
            "explanation": "A 'climb' indicates a positive or increasing trend."
        },
        {
            "question": "In a table, if Row A represents Sales and Row B represents Profit, how do you calculate Profit Margin percentage?",
            "options": ["(A/B)*100", "(B/A)*100", "(A-B)*100", "(A+B)*100"],
            "answer": "(B/A)*100",
            "explanation": "Profit Margin % = (Profit / Sales) * 100."
        },
        {
            "question": "If a scatter plot shows a tight positive grouping, what is the correlation?",
            "options": ["Negative", "Positive", "None", "Random"],
            "answer": "Positive",
            "explanation": "A tight grouping trending upwards indicates a strong positive correlation."
        },
        {
            "question": "True/False: A histogram is used to show the distribution of numerical data.",
            "options": ["True", "False", "Partially True", "Unknown"],
            "answer": "True",
            "explanation": "Histograms are specific for representing frequency distributions of data."
        },
        {
            "question": "If 360 degrees represents $1,000,000, how much does 90 degrees represent?",
            "options": ["$100,000", "$250,000", "$500,000", "$750,000"],
            "answer": "$250,000",
            "explanation": "90 degrees is 1/4th of 360. $1,000,000 / 4 = $250,000."
        },
        {
            "question": "Which chart is best for showing parts of a whole?",
            "options": ["Bar Chart", "Pie Chart", "Line Graph", "Scatter Plot"],
            "answer": "Pie Chart",
            "explanation": "Pie charts visually represent proportions of a whole."
        },
        {
            "question": "Which graph is best for showing trends over time?",
            "options": ["Pie Chart", "Line Graph", "Histogram", "Scatter Plot"],
            "answer": "Line Graph",
            "explanation": "Line graphs are perfect for connecting data points over time."
        },
        {
            "question": "Calculate the mean of 10, 20, 30, 40, 50.",
            "options": ["25", "30", "35", "40"],
            "answer": "30",
            "explanation": "Mean = (10+20+30+40+50)/5 = 150/5 = 30."
        }
    ]
}

def generate_aptitude_questions(topic: str = "Quantitative Aptitude") -> list:
    """Generates 10 MCQ questions based on the selected topic."""
    import random
    questions = APTITUDE_TOPICS.get(topic, APTITUDE_TOPICS["Quantitative Aptitude"])
    return questions

def evaluate_aptitude_answers(answers: dict, topic: str = "Quantitative Aptitude") -> list:
    """
    Evaluates MCQ answers and returns detailed feedback.
    """
    evaluations = []
    questions_data = APTITUDE_TOPICS.get(topic, APTITUDE_TOPICS["Quantitative Aptitude"])
    
    # answers is a dict of { "Question Text": "User Selection" }
    for q_data in questions_data:
        q_text = q_data["question"]
        user_answer = answers.get(q_text, "")
        correct_answer = q_data["answer"]
        is_correct = (user_answer == correct_answer)
        explanation = q_data["explanation"]
        
        evaluations.append({
            "questionText": q_text,
            "userAnswer": user_answer,
            "correctAnswer": correct_answer,
            "isCorrect": is_correct,
            "explanation": explanation
        })
        
    return evaluations
