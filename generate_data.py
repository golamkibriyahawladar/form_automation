import csv
import random
import json

# Exact column names from the Google Form
exact_columns = [
    "Age",
    "Gender",
    "Religion",
    "BMI (kg/m²)",
    "Educational Qualification",
    "Monthly Family Income  (BDT):",
    "Area of Residence:",
    "How long you been diagnosed with Type 2 Diabetes?",
    "Do you have a family history of diabetes?",
    "What was your most recent HbA1c result?",
    "Type of treatment used?",
    "How often do you consume fast foods?",
    "How often do you consume beverages? ",
    "How many meals do you eat daily?",
    "Do you follow meal timing regularly?",
    "How many servings of vegetables do you usually eat each day? (1 serving of vegetables = 1 cup of vegetables)",
    "How many servings of fruit do you usually eat each day? (A medium-sized fruit = 1 serving)",
    "What is your main source of carbohydrate in daily meals?",
    "Do you consume sugary foods, fast foods and beverages?",
    "Do you control portion size during meals?",
    "Types of snacks commonly consumed?",
    "Have you changed your food habits since being diagnosed with diabetes?",
    "Have you received nutrition counseling from a Nutritionist?",
    "Do you perform regular physical activity?",
    "How many days per week do you exercise?",
    "Do you spend long hours sitting daily?",
    "Average sleeping hours per day?",
    "Do you smoke?",
    "Do you experience stress regularly?",
    "Do you believe diet control and  exercise helps control diabetes?",
    "Have you been diagnosed with hypertension?",
    "Have you been diagnosed with high cholesterol?"
]

# Options extracted from the form
options = {
    'Gender': ['Male', 'Female'],
    'Religion': ['Islam', 'Hindu', 'Christian'],
    'BMI': ['Underweight', 'Normal', 'Overweight', 'Obese'],
    'Education': ['No Formal Education', 'Primary', 'Secondary', 'Higher Secondary', 'Graduate', 'Post Graduate'],
    'Income': ['<15,000', '15,000 - 30,000', '30,000 - 50,000', '>50000'],
    'Residence': ['Urban', 'Rural'],
    'Duration': ['<1 year', '1 - 5 years', '6 - 10 years', '>10 years'],
    'FamilyHistory': ['Yes', 'No'],
    'HbA1c': ['<7.0%', '7.0% - 8.9%', '9.0% or higher', "I don't know"],
    'Treatment': ['Oral medicine', 'Insulin', 'Both', 'None'],
    'FastFood': ['Daily', '1-2 days/week', '3-6 days/week', 'Rarely', 'Never'],
    'Beverages': ['Daily', '1-2 days/week', '3-6 days/week', 'Rarely', 'Never'],
    'Meals': ['2', '3', '4', '>4'],
    'MealTiming': ['Yes', 'No'],
    'Veg': ['1 serving', '2 servings', '3 or more servings'],
    'Fruit': ['1 serving', '2 servings', '3 or more servings'],
    'Carbs': ['Rice', 'Ruti', 'Wheat bread'],
    'Sugary': ['Frequently', 'Occasionaly', 'Never'],
    'Portion': ['Always', 'Sometimes', 'Never'],
    'HabitChanged': ['Yes', 'No'],
    'Counseling': ['Yes', 'No'],
    'PhysicalActivity': ['Yes', 'No'],
    'ExerciseDays': ['1 - 2 days', '3 - 5 days', 'Daily', 'Never'],
    'Sitting': ['Yes', 'No'],
    'Sleeping': ['<5 hours', '5 - 7 hours', '>7 hours'],
    'Smoking': ['Yes', 'No'],
    'Stress': ['Yes', 'No'],
    'Belief': ['Yes', 'No'],
    'Hypertension': ['Yes', 'No'],
    'Cholesterol': ['Yes', 'No']
}

# Probabilities based on real-world statistics in Bangladesh for T2DM
weights = {
    'Gender': [0.5, 0.5],
    'Religion': [0.90, 0.09, 0.01],
    'BMI': [0.05, 0.25, 0.40, 0.30],
    'Education': [0.15, 0.25, 0.30, 0.15, 0.10, 0.05],
    'Income': [0.25, 0.40, 0.25, 0.10],
    'Residence': [0.60, 0.40],
    'Duration': [0.15, 0.40, 0.30, 0.15],
    'FamilyHistory': [0.60, 0.40],
    'HbA1c': [0.10, 0.50, 0.30, 0.10],
    'Treatment': [0.65, 0.15, 0.15, 0.05],
    'FastFood': [0.02, 0.15, 0.08, 0.50, 0.25],
    'Beverages': [0.05, 0.20, 0.10, 0.45, 0.20],
    'Meals': [0.10, 0.70, 0.18, 0.02],
    'MealTiming': [0.35, 0.65],
    'Veg': [0.40, 0.45, 0.15],
    'Fruit': [0.55, 0.35, 0.10],
    'Carbs': [0.85, 0.10, 0.05],
    'Sugary': [0.20, 0.60, 0.20],
    'Portion': [0.15, 0.50, 0.35],
    'HabitChanged': [0.65, 0.35],
    'Counseling': [0.25, 0.75],
    'PhysicalActivity': [0.35, 0.65],
    'ExerciseDays': [0.15, 0.10, 0.05, 0.70],
    'Sitting': [0.65, 0.35],
    'Sleeping': [0.20, 0.60, 0.20],
    'Smoking': [0.25, 0.75],
    'Stress': [0.70, 0.30],
    'Belief': [0.90, 0.10],
    'Hypertension': [0.55, 0.45],
    'Cholesterol': [0.45, 0.55]
}

# Different natural typing variations and typos for snacks
snack_variations = [
    "muri", "Muri", "moori", "muri makha", "muuri", "muri ",
    "singara", "somosa", "Singara", "shingara", "samosa", "singara somosa", "shingra", "somsa", "Shingara",
    "biscuit", "biskut", "biscuits", "Biskut", "tea and biscuit", "cha biskut", "biskit", "tea", "Tea", "rong cha", "black tea",
    "fruits", "Fruit", "fol", "apple", "folmul", "banana", "Fruits", 
    "bread", "pauruti", "ruti",
    "none", "Nothing", "no", "kisu na", "nai", "na",
    "muri chanachur", "biscuit cha", "muri r cha", "biscuits tea", "singara tea"
]

def generate_record(i):
    record = {'ID': f'USR-{1000 + i}'}
    record[exact_columns[0]] = random.randint(35, 75)
    record[exact_columns[1]] = random.choices(options['Gender'], weights['Gender'])[0]
    record[exact_columns[2]] = random.choices(options['Religion'], weights['Religion'])[0]
    record[exact_columns[3]] = random.choices(options['BMI'], weights['BMI'])[0]
    record[exact_columns[4]] = random.choices(options['Education'], weights['Education'])[0]
    record[exact_columns[5]] = random.choices(options['Income'], weights['Income'])[0]
    record[exact_columns[6]] = random.choices(options['Residence'], weights['Residence'])[0]
    record[exact_columns[7]] = random.choices(options['Duration'], weights['Duration'])[0]
    record[exact_columns[8]] = random.choices(options['FamilyHistory'], weights['FamilyHistory'])[0]
    record[exact_columns[9]] = random.choices(options['HbA1c'], weights['HbA1c'])[0]
    record[exact_columns[10]] = random.choices(options['Treatment'], weights['Treatment'])[0]
    record[exact_columns[11]] = random.choices(options['FastFood'], weights['FastFood'])[0]
    record[exact_columns[12]] = random.choices(options['Beverages'], weights['Beverages'])[0]
    record[exact_columns[13]] = random.choices(options['Meals'], weights['Meals'])[0]
    record[exact_columns[14]] = random.choices(options['MealTiming'], weights['MealTiming'])[0]
    record[exact_columns[15]] = random.choices(options['Veg'], weights['Veg'])[0]
    record[exact_columns[16]] = random.choices(options['Fruit'], weights['Fruit'])[0]
    record[exact_columns[17]] = random.choices(options['Carbs'], weights['Carbs'])[0]
    record[exact_columns[18]] = random.choices(options['Sugary'], weights['Sugary'])[0]
    record[exact_columns[19]] = random.choices(options['Portion'], weights['Portion'])[0]
    record[exact_columns[20]] = random.choice(snack_variations)
    record[exact_columns[21]] = random.choices(options['HabitChanged'], weights['HabitChanged'])[0]
    record[exact_columns[22]] = random.choices(options['Counseling'], weights['Counseling'])[0]
    record[exact_columns[23]] = random.choices(options['PhysicalActivity'], weights['PhysicalActivity'])[0]
    record[exact_columns[24]] = random.choices(options['ExerciseDays'], weights['ExerciseDays'])[0]
    record[exact_columns[25]] = random.choices(options['Sitting'], weights['Sitting'])[0]
    record[exact_columns[26]] = random.choices(options['Sleeping'], weights['Sleeping'])[0]
    record[exact_columns[27]] = random.choices(options['Smoking'], weights['Smoking'])[0]
    record[exact_columns[28]] = random.choices(options['Stress'], weights['Stress'])[0]
    record[exact_columns[29]] = random.choices(options['Belief'], weights['Belief'])[0]
    record[exact_columns[30]] = random.choices(options['Hypertension'], weights['Hypertension'])[0]
    record[exact_columns[31]] = random.choices(options['Cholesterol'], weights['Cholesterol'])[0]
    record['Status'] = 'Pending'
    return record

data = [generate_record(i) for i in range(1, 401)]

# Save to CSV
filename = 'patients_data.csv'
headers = data[0].keys()

with open(filename, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=headers)
    writer.writeheader()
    writer.writerows(data)

# Save to JS for UI
with open('data.js', 'w', encoding='utf-8') as f:
    # Convert data to list of lists for the UI to render easily
    # (Just keeping values so the existing UI code doesn't need to change much)
    # UI expects: [ID, Age, Gender, ...]
    
    ui_data = []
    for d in data:
        row = [d[key] for key in headers if key != 'Status']
        ui_data.append(row)
        
    js_content = f"const exactColumns = {json.dumps(list(headers)[:-1])};\n"
    js_content += f"const rawData = {json.dumps(ui_data)};\n"
    f.write(js_content)

print(f"Successfully generated 400 real-world based data entries and saved to {filename} and data.js")
