


import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split

# Load datasets
df = pd.read_csv("Training.csv")
Remedies = pd.read_csv("Home_Remedies.csv")
Hospitals = pd.read_csv("HospitalsInIndia.csv")

# Clean hospital data
Hospitals["Pincode"] = Hospitals["Pincode"].fillna(Hospitals["Pincode"].mean())

# Remove unwanted columns
df = df.loc[:, ~df.columns.str.contains("^Unnamed")]
df.drop_duplicates(inplace=True)

# Encode labels (disease column)
label_encoder = LabelEncoder()
df["Disease_Encoded"] = label_encoder.fit_transform(df["Disease"])

# Prepare features and encoded target
x = df.iloc[:, :-2]  # All symptom columns
y = df["Disease_Encoded"]

# Train/test split
x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)

# Train KNN model
knn_model = KNeighborsClassifier(n_neighbors=5)
knn_model.fit(x_train, y_train)

# ===========================
# Functions
# ===========================

def predict_disease(user_symptoms):
    symptom_dict = {symptom: 0 for symptom in x.columns}
    for symptom in user_symptoms:
        if symptom in symptom_dict:
            symptom_dict[symptom] = 1
    input_data = np.array(list(symptom_dict.values())).reshape(1, -1)
    predicted_label = knn_model.predict(input_data)[0]
    predicted_disease = label_encoder.inverse_transform([predicted_label])[0]
    return predicted_disease

def get_remedies(predicted_disease):
    remedy_info = Remedies[Remedies['Disease'] == predicted_disease][['Home Remedy', 'Description']]
    if not remedy_info.empty:
        row = remedy_info.iloc[0]
        return row['Home Remedy'], row['Description']
    else:
        return "No remedy", "No description available."

def find_nearby_hospitals(user_location, user_address):
    nearby_hospitals = Hospitals[
        (Hospitals['City'].str.lower().str.strip() == user_location.lower().strip()) &
        (Hospitals['LocalAddress'].str.lower().str.replace(" ", "").str.contains(user_address.lower().replace(" ", ""), na=False, regex=False))
    ]
    return nearby_hospitals[["Hospital", "LocalAddress"]] if not nearby_hospitals.empty else None
