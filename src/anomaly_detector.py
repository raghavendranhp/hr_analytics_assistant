#import necessary libraries
import pandas as pd
import numpy as np
from scipy import stats
import sys
import os

#add project root to path for relative imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.config import ANOMALY_THRESHOLD

class AnomalyDetector:
    def __init__(self, df):
        self.df = df
        self.anomalies = []
        self.insights = []

    def detect_attendance_anomalies(self):
        #calculate z-scores for attendance to find statistical outliers
        z_scores = np.abs(stats.zscore(self.df['Attendance_Percentage']))
        
        #filter rows where z-score exceeds the threshold defined in config
        outliers = self.df[z_scores > ANOMALY_THRESHOLD]
        
        if not outliers.empty:
            count = len(outliers)
            self.anomalies.append({
                "type": "numerical",
                "metric": "attendance",
                "count": count,
                "description": f"found {count} employees with statistically anomalous attendance records."
            })
            
    def detect_attrition_trends(self):
        #group by department and calculate attrition rates
        dept_stats = self.df.groupby('Department')['Attrition'].apply(
            lambda x: (x == 'Yes').mean() * 100
        ).reset_index()
        
        dept_stats.columns = ['Department', 'Attrition_Rate']
        
        #calculate overall average attrition
        overall_avg = (self.df['Attrition'] == 'Yes').mean() * 100
        
        #find departments with attrition significantly higher than average
        high_attrition_depts = dept_stats[dept_stats['Attrition_Rate'] > overall_avg * 1.5]
        
        for _, row in high_attrition_depts.iterrows():
            self.anomalies.append({
                "type": "trend",
                "metric": "attrition",
                "department": row['Department'],
                "rate": round(row['Attrition_Rate'], 2),
                "description": f"attrition in the {row['Department']} department is highly elevated at {round(row['Attrition_Rate'], 2)}%."
            })

        #check the specific anomaly segment injected during data generation
        sales_newbies = self.df[(self.df['Department'] == 'Sales') & (self.df['Years_At_Company'] < 2)]
        if not sales_newbies.empty:
            sales_newbie_attrition = (sales_newbies['Attrition'] == 'Yes').mean() * 100
            
            #flag if this specific segment is critically high
            if sales_newbie_attrition > overall_avg * 2:
                self.anomalies.append({
                    "type": "specific_trend",
                    "metric": "attrition",
                    "department": "Sales",
                    "segment": "new employees (< 2 years)",
                    "rate": round(sales_newbie_attrition, 2),
                    "description": f"critical attrition rate of {round(sales_newbie_attrition, 2)}% detected among new sales employees."
                })

    def run_detection(self):
        #clear previous runs
        self.anomalies = []
        
        #execute all detection methods
        self.detect_attendance_anomalies()
        self.detect_attrition_trends()
        
        return self.anomalies

    def generate_basic_insights(self):
        #clear previous insights
        self.insights = []
        
        #convert detected anomalies into the requested simple insight format
        for anomaly in self.anomalies:
            #determine risk level based on keywords
            risk_level = "High" if "critical" in anomaly["description"] or "highly elevated" in anomaly["description"] else "Medium"
            
            self.insights.append({
                "insight": anomaly["description"],
                "risk": risk_level
            })
            
        return self.insights