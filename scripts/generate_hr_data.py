import pandas as pd
import numpy as np
import random
import os

#set random seed for reproducibility
np.random.seed(42)
random.seed(42)

#define number of records minimum 3000
num_records = 3500

#define departments and roles
departments = ['Sales', 'Engineering', 'HR', 'Marketing', 'Operations']
roles_map = {
    'Sales': ['Sales Executive', 'Sales Representative', 'Manager'],
    'Engineering': ['Software Engineer', 'Data Scientist', 'Engineering Manager'],
    'HR': ['HR Generalist', 'Recruiter', 'HR Manager'],
    'Marketing': ['Marketing Analyst', 'Content Creator', 'Marketing Manager'],
    'Operations': ['Operations Analyst', 'Supply Chain Associate', 'Operations Manager']
}

#initialize lists to store data
data = []

#generate synthetic hr data
for i in range(num_records):
    emp_id = f"EMP{i+1000}"
    age = np.random.randint(22, 60)
    dept = random.choice(departments)
    role = random.choice(roles_map[dept])
    
    #base metrics
    years_at_company = np.random.randint(0, min(age - 20, 15))
    monthly_income = np.random.randint(4000, 15000)
    
    #simulate performance and engagement on a 1 to 5 scale
    performance_score = np.random.choice([1, 2, 3, 4, 5], p=[0.05, 0.15, 0.5, 0.2, 0.1])
    engagement_score = np.random.choice([1, 2, 3, 4, 5], p=[0.1, 0.2, 0.4, 0.2, 0.1])
    
    #simulate attendance percentage
    attendance_percentage = np.random.uniform(85.0, 100.0)
    
    #lower engagement leads to lower attendance
    if engagement_score <= 2:
        attendance_percentage = np.random.uniform(65.0, 85.0)
        
    #simulate attrition logic based on engagement, attendance, and income
    attrition_prob = 0.05
    if engagement_score <= 2:
        attrition_prob += 0.25
    if attendance_percentage < 80.0:
        attrition_prob += 0.15
    if performance_score <= 2:
        attrition_prob += 0.10
        
    #introduce a specific anomaly for day 2 testing
    #example: high attrition in sales for new employees
    if dept == 'Sales' and years_at_company < 2:
        attrition_prob += 0.35
        
    is_attrition = 'Yes' if random.random() < attrition_prob else 'No'
    
    #append record
    data.append([
        emp_id, age, dept, role, years_at_company, monthly_income, 
        round(attendance_percentage, 2), performance_score, engagement_score, is_attrition
    ])

#create dataframe
df = pd.DataFrame(data, columns=[
    'Employee_ID', 'Age', 'Department', 'Job_Role', 'Years_At_Company', 
    'Monthly_Income', 'Attendance_Percentage', 'Performance_Score', 
    'Engagement_Score', 'Attrition'
])

#ensure directory exists to match folder structure
os.makedirs(r'D:\OFFICE\Tasks\hr_analytics_assistant\data\raw', exist_ok=True)

#save to csv
file_path = r'D:\OFFICE\Tasks\hr_analytics_assistant\data\raw\hr_dataset.csv'
df.to_csv(file_path, index=False)

print(f"successfully generated {num_records} hr records and saved to {file_path}")