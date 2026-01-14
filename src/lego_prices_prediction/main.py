from lego_prices_prediction.clean_data import clean_lego_data_by_name_contains
from lego_prices_prediction.training_set_creator import create_training_set
from lego_prices_prediction.prices_prediction import randomForest, xgbRegressor

import pandas as pd


def main():
    # Czyszczenie danych z eBay
    # clean_lego_data_by_name_contains()

    # Tworzenie zestawu treningowego
    # create_training_set()

    
    print("Random Forest 1")
    randomForest()


    print("XGBoost Regressor")
    xgbRegressor()

if __name__ == "__main__":
    main()