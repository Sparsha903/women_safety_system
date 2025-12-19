import pandas as pd
import numpy as np
import os
import warnings

warnings.filterwarnings('ignore')


class DataProcessor:
    def __init__(self):
        self.processed_data = None

    def load_and_preprocess_data(self, data_path=None):
        """Load and preprocess crime data - SIMPLIFIED VERSION"""
        print("🔄 Loading data...")

        # Try to load actual data
        if data_path and os.path.exists(data_path):
            df = pd.read_csv(data_path)
            print("✅ Loaded actual crime data")
        else:
            print("📊 Generating sample data for demo...")
            df = self.generate_sample_data()

        # Simple preprocessing
        df = self.simple_preprocess(df)

        # Calculate safety metrics
        df = self.calculate_safety_metrics(df)

        self.processed_data = df
        return df

    def generate_sample_data(self):
        """Generate sample data if real data is not available"""
        # Simple sample data
        states = ['Maharashtra', 'Delhi', 'Karnataka', 'Tamil Nadu', 'Uttar Pradesh']
        districts = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Lucknow']
        years = [2020, 2021, 2022]

        data = []
        for state, district in zip(states, districts):
            for year in years:
                data.append({
                    'STATE': state,
                    'DISTRICT': district,
                    'YEAR': year,
                    'Rape': np.random.randint(10, 100),
                    'Kidnapping': np.random.randint(5, 50),
                    'Assault': np.random.randint(20, 150)
                })

        return pd.DataFrame(data)

    def simple_preprocess(self, df):
        """Simple data cleaning"""
        # Standardize column names
        if 'STATE/UT' in df.columns:
            df = df.rename(columns={'STATE/UT': 'STATE'})
        if 'District' in df.columns:
            df = df.rename(columns={'District': 'DISTRICT'})
        if 'Year' in df.columns:
            df = df.rename(columns={'Year': 'YEAR'})

        # Fill missing values
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        df[numeric_columns] = df[numeric_columns].fillna(0)

        return df

    def calculate_safety_metrics(self, df):
        """Calculate safety scores"""
        # Identify crime columns (excluding year and other non-crime columns)
        crime_columns = []
        for col in df.columns:
            if col not in ['STATE', 'DISTRICT', 'YEAR'] and df[col].dtype in [np.int64, np.float64]:
                crime_columns.append(col)

        # Total crimes
        df['total_crimes'] = df[crime_columns].sum(axis=1)

        # Simple risk score (0-100)
        if df['total_crimes'].max() > 0:
            df['risk_score'] = (df['total_crimes'] / df['total_crimes'].max()) * 100
        else:
            df['risk_score'] = 50

        # Safety status (1 = unsafe, 0 = safe)
        risk_threshold = df['risk_score'].median()  # Use median as threshold
        df['safety_status'] = (df['risk_score'] > risk_threshold).astype(int)

        print(f"✅ Calculated safety metrics for {len(df)} records")
        return df


# Test the data processor
if __name__ == "__main__":
    processor = DataProcessor()
    data = processor.load_and_preprocess_data("data/crime_in_india.csv")
    print(data.head())