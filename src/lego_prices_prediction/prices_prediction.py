import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import joblib
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from xgboost import XGBRegressor

def load_data(file_path: str) -> pd.DataFrame:
    """Load data from a CSV file into a pandas DataFrame and rename columns for clarity."""

    df = pd.read_csv("data//clean_data//lego_training_set.csv")

    return df.rename(columns={
    "Base_ID": "set_id",
    "name": "set_name",
    "year": "release_year",
    "median_price": "price_usd"
})

def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """Preprocess the DataFrame by calculating the age of each LEGO set and removing the release year column."""

    CURRENT_YEAR = 2026
    df["age"] = CURRENT_YEAR - df["release_year"]

    df = df.drop(columns=["release_year"])

    lower_q = 0.2  # dolne 20% -> małe zestawy
    upper_q = 0.9  # górne 10% -> bardzo duże zestawy (bo 1 - 0.9 = 0.1)  # np. do 3000 elementów

    min_parts = df["num_parts"].quantile(lower_q)
    max_parts = df["num_parts"].quantile(upper_q)

    df = df[(df["num_parts"] >= min_parts) & (df["num_parts"] <= max_parts)]

    return df

def get_features_and_target(df: pd.DataFrame):
    """Separate the DataFrame into features and target variable."""

    X = df[["theme_id", "num_parts", "condition", "age"]]
    y = df["price_usd"]

    """ Map categorical 'condition' feature to numerical values."""


    X.loc[:, "condition"] = X["condition"].map({"Used": 0, "New": 1})
    X["condition"] = X["condition"].astype(int)

    """ One-hot encode the 'theme_id' categorical feature."""
    X = pd.get_dummies(X, columns=["theme_id"], drop_first=True)

    return X, y

def prepareTraingAndTestSets(file_path: str):

    df = load_data(file_path)
    df = preprocess_data(df)
    x, y = get_features_and_target(df)

    """Prepare training and test sets from features and target variable."""
    x_train, X_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42
    )

    y_train_log = np.log1p(y_train)
    y_test_log = np.log1p(y_test)

    return x_train, X_test, y_train_log, y_test_log

def evaluate_model(x_train, x_test, y_train, y_test, model, model_name: str):
    """Evaluate the model and print performance metrics."""

    y_train_pred = model.predict(x_train)
    y_test_pred = model.predict(x_test)

    
    # metrics
    train_mae = mean_absolute_error(y_train, y_train_pred)
    train_mse = mean_squared_error(y_train, y_train_pred)
    train_r2  = r2_score(y_train, y_train_pred)
    
    test_mae  = mean_absolute_error(y_test, y_test_pred)
    test_mse  = mean_squared_error(y_test, y_test_pred)
    test_r2   = r2_score(y_test, y_test_pred)
    
    results_text = f"""
===========================
Results summary for the model: {model_name}
Training Set Evaluation:
MAE: {train_mae:.2f}
MSE: {train_mse:.2f}
R2: {train_r2:.2f}

Test Set Evaluation:
MAE: {test_mae:.2f}
MSE: {test_mse:.2f}
R2: {test_r2:.2f}
===========================
"""
    # Wypisz na ekran
    print(results_text)
    
    # Dopisz do pliku
    with open("data/results.txt", "a") as f:
        f.write(results_text)

    print("Results summary for the model:" + model_name)

    print("Training Set Evaluation:")
    print(f"MAE: {train_mae:.2f}")
    print(f"MSE: {train_mse:.2f}")
    print(f"R²: {train_r2:.2f}") 

    print("\nTest Set Evaluation:")
    print(f"MAE: {test_mae:.2f}")
    print(f"MSE: {test_mse:.2f}")
    print(f"R²: {test_r2:.2f}")


def save_model(model, x_train, model_name: str):
    """Save the trained model to a file."""
    joblib.dump(model, "results/" + model_name + ".pkl")
    joblib.dump(list(x_train.columns), "results/" + model_name + "_features.pkl")



def randomForest():
    """Train a Random Forest model"""
    print("Random Forest Model Training")

    x_train, X_test, y_train_log, y_test_log = prepareTraingAndTestSets("clean_data/lego_training_set.csv")

    print("Training Random Forest model...")
    model = RandomForestRegressor(
    n_estimators=200,
    max_depth=15,
    min_samples_leaf=5,
    random_state=42
    )

    model.fit(x_train, y_train_log)

    evaluate_model(x_train, X_test, y_train_log, y_test_log, model, "Random Forest")

    """ Save the model and feature names """
    save_model(model, x_train, "lego_price_random_forest")


def xgbRegressor():
    """Train a XGBRegressor model"""

    print("XGBRegressor Model Training")

    x_train, X_test, y_train_log, y_test_log = prepareTraingAndTestSets("clean_data/lego_training_set.csv")


    print("Training XGBRegressor model...")
   
    xgb = XGBRegressor(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=4
    )

    xgb.fit(x_train, y_train_log)
    evaluate_model(x_train, X_test, y_train_log, y_test_log, xgb, "XGBoost")

    """ Save the model and feature names """
    save_model(xgb, x_train, "lego_price_xgboost")
