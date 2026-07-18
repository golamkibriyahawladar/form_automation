import csv
import random
import json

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

options = {
    'Gender': ['Male', 'Female'],
    'Religion': ['Islam', 'Hindu', 'Christian'],
    'BMI': ['Underweight', 'Normal', 'Overweight', 'Obese'],
    'Education': ['No Formal Education', 'Primary', 'Secondary', 'Higher Secondary', 'Graduate', 'Post Graduate'],
    'Income': ['<15,000 ', '15,000 - 30,000 ', '30,000 - 50,000 ', '>50000 '],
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
    
    # Core Demographics
    age = random.randint(35, 75)
    gender = random.choices(options['Gender'], [0.5, 0.5])[0]
    
    record[exact_columns[0]] = age
    record[exact_columns[1]] = gender
    record[exact_columns[2]] = random.choices(options['Religion'], [0.90, 0.09, 0.01])[0]
    record[exact_columns[4]] = random.choices(options['Education'], [0.15, 0.25, 0.30, 0.15, 0.10, 0.05])[0]
    record[exact_columns[5]] = random.choices(options['Income'], [0.25, 0.40, 0.25, 0.10])[0]
    record[exact_columns[6]] = random.choices(options['Residence'], [0.60, 0.40])[0]
    
    # BMI logic: Females have slightly higher obesity rate in BD
    if gender == 'Female':
        bmi = random.choices(options['BMI'], [0.03, 0.20, 0.42, 0.35])[0]
    else:
        bmi = random.choices(options['BMI'], [0.05, 0.25, 0.45, 0.25])[0]
    record[exact_columns[3]] = bmi
    
    # Diabetes Duration logic: Younger age -> shorter duration
    if age < 45:
        duration = random.choices(options['Duration'], [0.40, 0.50, 0.10, 0.0])[0]
    elif age < 55:
        duration = random.choices(options['Duration'], [0.10, 0.40, 0.40, 0.10])[0]
    else:
        duration = random.choices(options['Duration'], [0.05, 0.25, 0.30, 0.40])[0]
    record[exact_columns[7]] = duration
    
    record[exact_columns[8]] = random.choices(options['FamilyHistory'], [0.60, 0.40])[0]
    record[exact_columns[9]] = random.choices(options['HbA1c'], [0.10, 0.50, 0.30, 0.10])[0]
    
    # Treatment logic: longer duration -> more insulin
    if duration in ['6 - 10 years', '>10 years']:
        treatment = random.choices(options['Treatment'], [0.40, 0.30, 0.28, 0.02])[0]
    else:
        treatment = random.choices(options['Treatment'], [0.80, 0.05, 0.05, 0.10])[0]
    record[exact_columns[10]] = treatment
    
    record[exact_columns[11]] = random.choices(options['FastFood'], [0.02, 0.15, 0.08, 0.50, 0.25])[0]
    record[exact_columns[12]] = random.choices(options['Beverages'], [0.05, 0.20, 0.10, 0.45, 0.20])[0]
    record[exact_columns[13]] = random.choices(options['Meals'], [0.10, 0.70, 0.18, 0.02])[0]
    record[exact_columns[14]] = random.choices(options['MealTiming'], [0.35, 0.65])[0]
    record[exact_columns[15]] = random.choices(options['Veg'], [0.40, 0.45, 0.15])[0]
    record[exact_columns[16]] = random.choices(options['Fruit'], [0.55, 0.35, 0.10])[0]
    record[exact_columns[17]] = random.choices(options['Carbs'], [0.85, 0.10, 0.05])[0]
    record[exact_columns[18]] = random.choices(options['Sugary'], [0.20, 0.60, 0.20])[0]
    record[exact_columns[19]] = random.choices(options['Portion'], [0.15, 0.50, 0.35])[0]
    record[exact_columns[20]] = random.choice(snack_variations)
    
    record[exact_columns[21]] = random.choices(options['HabitChanged'], [0.65, 0.35])[0]
    record[exact_columns[22]] = random.choices(options['Counseling'], [0.25, 0.75])[0]
    
    # Physical activity logic: Females slightly less active structurally
    if gender == 'Female':
        phys_act = random.choices(options['PhysicalActivity'], [0.30, 0.70])[0]
        ex_days = random.choices(options['ExerciseDays'], [0.15, 0.05, 0.05, 0.75])[0]
    else:
        phys_act = random.choices(options['PhysicalActivity'], [0.45, 0.55])[0]
        ex_days = random.choices(options['ExerciseDays'], [0.15, 0.20, 0.10, 0.55])[0]
        
    if phys_act == 'No':
        ex_days = 'Never'
        
    record[exact_columns[23]] = phys_act
    record[exact_columns[24]] = ex_days
    
    record[exact_columns[25]] = random.choices(options['Sitting'], [0.65, 0.35])[0]
    record[exact_columns[26]] = random.choices(options['Sleeping'], [0.20, 0.60, 0.20])[0]
    
    # Smoking logic
    if gender == 'Female':
        smoke = random.choices(options['Smoking'], [0.01, 0.99])[0]
    else:
        smoke = random.choices(options['Smoking'], [0.45, 0.55])[0]
    record[exact_columns[27]] = smoke
    
    record[exact_columns[28]] = random.choices(options['Stress'], [0.70, 0.30])[0]
    record[exact_columns[29]] = random.choices(options['Belief'], [0.90, 0.10])[0]
    
    # Hypertension / Cholesterol logic: correlated with BMI
    if bmi in ['Overweight', 'Obese']:
        htn = random.choices(options['Hypertension'], [0.70, 0.30])[0]
        chol = random.choices(options['Cholesterol'], [0.65, 0.35])[0]
    else:
        htn = random.choices(options['Hypertension'], [0.40, 0.60])[0]
        chol = random.choices(options['Cholesterol'], [0.30, 0.70])[0]
        
    record[exact_columns[30]] = htn
    record[exact_columns[31]] = chol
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
    ui_data = []
    for d in data:
        row = [d[key] for key in headers] # Keep Status
        ui_data.append(row)
        
    js_content = f"var exactColumns = {json.dumps(list(headers))};\n"
    js_content += f"var rawData = {json.dumps(ui_data)};\n"
    f.write(js_content)

print(f"Successfully generated 400 highly correlated real-world based data entries and saved to {filename} and data.js")
