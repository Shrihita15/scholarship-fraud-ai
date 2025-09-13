import streamlit as st
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

st.title("🎓 Scholarship Fraud Detection - Training & Full Dataset Prediction")

# ✅ File uploader
uploaded_file = st.file_uploader("📂 Upload your dataset", type=["xlsx", "csv"])

if uploaded_file is not None:
    # ✅ Load dataset
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    # ✅ Clean column names
    df.columns = df.columns.str.strip()

    st.success("✅ Dataset uploaded successfully!")
    st.write("### 👀 Preview of Data")
    st.dataframe(df.head())

    st.write("### 🧾 Column Names")
    st.write(df.columns.tolist())

    # ✅ Features for training
    features = ['Income_Certificate_Amount', 'Actual_Income', 'Attendance',
                'Documents_Verified', 'Enrollment_Status', 'Application_State',
                'Scholarship_Amount']

    # ✅ Detect label column
    label_col = "Fraud" if "Fraud" in df.columns else "Is_Fraud"

    if label_col not in df.columns:
        st.error(f"❌ Column '{label_col}' not found in the dataset. Please check your file.")
    else:
        try:
            X = df[features]
            y = df[label_col]

            # ✅ Encode categorical columns
            categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
            for col in categorical_cols:
                le = LabelEncoder()
                X[col] = le.fit_transform(X[col].astype(str))

            # ✅ Train-test split
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            # ✅ Train model
            model = RandomForestClassifier(n_estimators=100, random_state=42)
            model.fit(X_train, y_train)

            # ✅ Save model
            joblib.dump(model, "fraud_model.pkl")

            # ✅ Accuracy check
            acc = model.score(X_test, y_test)
            st.success(f"✅ Model trained successfully. Accuracy: {acc:.2f}")

            # ✅ Predict on full dataset
            df["Predicted_Fraud"] = model.predict(X)
            st.write("### 🧪 Full Dataset Fraud Prediction")
            st.dataframe(df)

            # ✅ Option to download predictions
            df.to_csv("fraud_predictions.csv", index=False)
            st.success("💾 Predictions saved as `fraud_predictions.csv`")

        except KeyError as e:
            st.error(f"❌ Missing feature column: {e}")
        except Exception as e:
            st.error(f"❌ An unexpected error occurred: {e}")
else:
    st.info("📌 Please upload a dataset to begin.")
