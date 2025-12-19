import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score
import joblib
import warnings

warnings.filterwarnings('ignore')


class SafetyModel:
    def __init__(self):
        self.model = None
        self.label_encoder = None
        self.feature_columns = None

    def train_model(self, data):
        """Train a simple safety prediction model"""
        print("🤖 Training model...")

        if data is None or len(data) == 0:
            print("❌ No data to train on")
            return None

        # Prepare features
        feature_columns = ['total_crimes', 'risk_score', 'YEAR']

        # Encode state names to numbers
        self.label_encoder = LabelEncoder()
        data['state_encoded'] = self.label_encoder.fit_transform(data['STATE'])
        feature_columns.append('state_encoded')

        self.feature_columns = feature_columns

        # Prepare data for training
        X = data[feature_columns]
        y = data['safety_status']

        # Split data (80% training, 20% testing)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Train Random Forest model
        self.model = RandomForestClassifier(
            n_estimators=50,  # Smaller for faster training
            random_state=42,
            max_depth=5
        )

        self.model.fit(X_train, y_train)

        # Test the model
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        print(f"✅ Model trained with {accuracy:.2%} accuracy")

        return accuracy

    def predict_safety(self, state, total_crimes, risk_score, year):
        """Predict if a location is safe"""
        if self.model is None:
            return "Model not trained", 0.5

        # Encode state
        if state in self.label_encoder.classes_:
            state_encoded = self.label_encoder.transform([state])[0]
        else:
            state_encoded = 0  # Default for unknown states

        # Prepare input
        input_data = pd.DataFrame({
            'total_crimes': [total_crimes],
            'risk_score': [risk_score],
            'YEAR': [year],
            'state_encoded': [state_encoded]
        })

        # Make prediction
        prediction = self.model.predict(input_data)[0]
        probability = self.model.predict_proba(input_data)[0]

        safety_status = "UNSAFE 🚨" if prediction == 1 else "SAFE ✅"
        unsafe_probability = probability[1]  # Probability of being unsafe

        return safety_status, unsafe_probability

    def save_model(self, filepath):
        """Save the trained model"""
        model_data = {
            'model': self.model,
            'label_encoder': self.label_encoder,
            'feature_columns': self.feature_columns
        }
        joblib.dump(model_data, filepath)
        print(f"✅ Model saved to {filepath}")

    def load_model(self, filepath):
        """Load a trained model"""
        model_data = joblib.load(filepath)
        self.model = model_data['model']
        self.label_encoder = model_data['label_encoder']
        self.feature_columns = model_data['feature_columns']
        print(f"✅ Model loaded from {filepath}")


# Test the model
if __name__ == "__main__":
    from data_processing import DataProcessor

    # Load data
    processor = DataProcessor()
    data = processor.load_and_preprocess_data("data/crime_in_india.csv")

    # Train model
    model = SafetyModel()
    accuracy = model.train_model(data)

    # Test prediction
    if accuracy:
        status, prob = model.predict_safety("Maharashtra", 100, 75, 2022)
        print(f"Prediction: {status}, Probability: {prob:.2%}")import streamlit as st
import pandas as pd
import numpy as np
import os
import sys

# Add src folder to Python path so we can import our modules
sys.path.append('src')

# Set up the page
st.set_page_config(
    page_title="Women Safety Predictor",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Women Safety Zone Predictor")
st.markdown("### Simple ML-powered Safety Analysis")
st.markdown("---")

# Try to import our custom modules
try:
    from data_processing import DataProcessor
    from model_training import SafetyModel
    st.success("✅ All modules imported successfully!")
except ImportError as e:
    st.error(f"❌ Import error: {e}")
    st.info("Make sure data_processing.py and model_training.py are in the src/ folder")

# Demo data - we'll use this for testing
def create_demo_data():
    """Create sample data for demonstration"""
    states = ['Maharashtra', 'Delhi', 'Karnataka', 'Tamil Nadu', 'Uttar Pradesh']
    data = []
    for state in states:
        for year in [2020, 2021, 2022]:
            data.append({
                'STATE': state,
                'DISTRICT': f'{state} District',
                'YEAR': year,
                'total_crimes': np.random.randint(50, 200),
                'risk_score': np.random.randint(20, 80),
                'safety_status': np.random.choice([0, 1])
            })
    return pd.DataFrame(data)

# Load or create data
data_path = "data/crime_in_india.csv"
if os.path.exists(data_path):
    st.info("📊 Real crime data found! Loading...")
    try:
        processor = DataProcessor()
        data = processor.load_and_preprocess_data(data_path)
        st.success("✅ Real data loaded successfully!")
    except Exception as e:
        st.warning(f"⚠️ Could not load real data: {e}")
        st.info("Using demo data instead...")
        data = create_demo_data()
else:
    st.info("📊 Using demo data (real data file not found)")
    data = create_demo_data()

# Show data overview
st.subheader("📊 Data Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Records", len(data))
with col2:
    st.metric("States", data['STATE'].nunique())
with col3:
    st.metric("Years", data['YEAR'].nunique())
with col4:
    unsafe_pct = (data['safety_status'].sum() / len(data)) * 100
    st.metric("Unsafe Areas", f"{unsafe_pct:.1f}%")

# Show sample data
st.subheader("📋 Sample Data")
st.dataframe(data.head(10), use_container_width=True)

# Simple visualization
st.subheader("📈 Safety Distribution by State")

# Calculate average risk by state
state_risk = data.groupby('STATE').agg({
    'risk_score': 'mean',
    'safety_status': 'mean'
}).reset_index()

# Create a simple bar chart
st.bar_chart(state_risk.set_index('STATE')['risk_score'])

# Safety Prediction Tool
st.markdown("---")
st.subheader("🔮 Safety Prediction Tool")

with st.form("prediction_form"):
    st.write("Enter location details to assess safety:")

    col1, col2 = st.columns(2)

    with col1:
        state = st.selectbox("Select State", options=sorted(data['STATE'].unique()))
        total_crimes = st.slider("Total Crimes Reported", 0, 500, 100)

    with col2:
        risk_score = st.slider("Risk Score", 0, 100, 50)
        year = st.number_input("Year", 2018, 2030, 2023)

    submitted = st.form_submit_button("🔍 Analyze Safety")

    if submitted:
        st.markdown("---")
        st.subheader("📊 Safety Analysis Result")

        # Simple rule-based assessment
        if risk_score > 75:
            st.error("## 🚨 HIGH RISK - UNSAFE ZONE")
            st.warning("""
            **Safety Recommendations:**
            - Avoid traveling alone, especially at night
            - Stay in well-lit, populated areas
            - Share your location with trusted contacts
            - Use verified transportation services
            """)
        elif risk_score > 50:
            st.warning("## ⚠️ MODERATE RISK - BE CAUTIOUS")
            st.info("""
            **Safety Recommendations:**
            - Stay alert in unfamiliar areas
            - Avoid isolated locations
            - Keep emergency contacts handy
            - Trust your instincts
            """)
        else:
            st.success("## ✅ LOW RISK - RELATIVELY SAFE")
            st.info("""
            **Safety Recommendations:**
            - Normal safety precautions recommended
            - Still be aware of your surroundings
            - Keep valuables secure
            """)

        # Show detailed metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Risk Level", f"{risk_score}/100")
        with col2:
            st.metric("Crime Level", f"{total_crimes} reported")
        with col3:
            st.metric("Location", state)

# Additional Information
st.markdown("---")
st.subheader("ℹ️ About This Tool")

st.markdown("""
This Women Safety Zone Predictor helps analyze safety levels across different regions based on crime data.

**How it works:**
1. **Data Analysis**: Processes crime statistics from various regions
2. **Risk Assessment**: Calculates safety scores based on multiple factors
3. **Predictive Modeling**: Uses machine learning to identify unsafe zones

**Current Features:**
- 📊 Data visualization and analysis
- 🔮 Safety prediction based on risk factors  
- 📈 Comparative analysis across states
- 🗺️ Interactive safety maps (coming soon)

**Next Steps:**
- Add real crime data training
- Include more detailed district-level analysis
- Implement interactive maps
- Add real-time safety alerts
""")

st.success("🚀 Application loaded successfully! Ready to analyze safety data.")