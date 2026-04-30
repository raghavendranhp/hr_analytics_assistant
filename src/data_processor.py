import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

class DataProcessor:
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None
        self.cleaned_df = None

    def load_and_clean_data(self):
        #load data from csv
        try:
            self.df = pd.read_csv(self.file_path)
        except Exception as e:
            print(f"error loading file: {e}")
            return None

        #create a copy for cleaning
        self.cleaned_df = self.df.copy()

        #drop duplicates
        initial_rows = len(self.cleaned_df)
        self.cleaned_df.drop_duplicates(inplace=True)
        dropped_dupes = initial_rows - len(self.cleaned_df)

        #handle missing values by filling numeric with median and categorical with mode
        numeric_cols = self.cleaned_df.select_dtypes(include=[np.number]).columns
        categorical_cols = self.cleaned_df.select_dtypes(exclude=[object]).columns

        for col in numeric_cols:
            self.cleaned_df[col].fillna(self.cleaned_df[col].median(), inplace=True)
        
        for col in categorical_cols:
            if col not in numeric_cols:
                self.cleaned_df[col].fillna(self.cleaned_df[col].mode()[0], inplace=True)

        print(f"data cleaned: dropped {dropped_dupes} duplicates and handled missing values.")
        return self.cleaned_df

    def engineer_features(self):
        if self.cleaned_df is None:
            print("please run load_and_clean_data first.")
            return None

        #create derived columns for deeper analysis
        #categorize age into groups
        bins = [18, 30, 40, 50, 100]
        labels = ['18-30', '31-40', '41-50', '50+']
        self.cleaned_df['Age_Group'] = pd.cut(self.cleaned_df['Age'], bins=bins, labels=labels)

        #calculate engagement to performance ratio
        self.cleaned_df['Engage_Perf_Ratio'] = self.cleaned_df['Engagement_Score'] / self.cleaned_df['Performance_Score']

        #flag high risk employees based on simple heuristics
        self.cleaned_df['High_Risk_Flag'] = np.where(
            (self.cleaned_df['Engagement_Score'] <= 2) & (self.cleaned_df['Attendance_Percentage'] < 85),
            1, 0
        )

        print("feature engineering complete.")
        return self.cleaned_df

    def get_basic_metrics(self):
        if self.cleaned_df is None:
            return {}

        #calculate core metrics for the dashboard
        total_employees = len(self.cleaned_df)
        avg_income = self.cleaned_df['Monthly_Income'].mean()
        avg_attendance = self.cleaned_df['Attendance_Percentage'].mean()
        attrition_rate = (self.cleaned_df['Attrition'] == 'Yes').mean() * 100

        metrics = {
            'total_employees': total_employees,
            'avg_monthly_income': round(avg_income, 2),
            'avg_attendance_pct': round(avg_attendance, 2),
            'attrition_rate_pct': round(attrition_rate, 2)
        }
        return metrics

    def generate_eda_charts(self, output_dir="data/processed/"):
        if self.cleaned_df is None:
            print("data not loaded.")
            return

        os.makedirs(output_dir, exist_ok=True)
        
        #set style for plots
        sns.set_theme(style="whitegrid")

        #attrition distribution
        plt.figure(figsize=(6, 4))
        sns.countplot(data=self.cleaned_df, x='Attrition', palette='pastel')
        plt.title("Employee Attrition Distribution")
        plt.savefig(os.path.join(output_dir, 'attrition_dist.png'))
        plt.close()

        #department vs attrition
        plt.figure(figsize=(10, 5))
        sns.countplot(data=self.cleaned_df, x='Department', hue='Attrition', palette='Set2')
        plt.title("Attrition by Department")
        plt.savefig(os.path.join(output_dir, 'dept_attrition.png'))
        plt.close()

        #correlation matrix for numeric features
        plt.figure(figsize=(8, 6))
        numeric_cols = self.cleaned_df.select_dtypes(include=[np.number])
        corr = numeric_cols.corr()
        sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f")
        plt.title("Numeric Feature Correlation")
        plt.savefig(os.path.join(output_dir, 'correlation_matrix.png'))
        plt.close()

        print(f"eda charts saved to {output_dir}")