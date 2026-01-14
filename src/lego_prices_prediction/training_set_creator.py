import os
import csv
import statistics

def create_training_set(clean_dir="data//clean_data"):
    """
    Tworzy lego_training_set.csv z medianami cen dla condition New i Used.
    Przy liczeniu mediany uwzględnia tylko ceny w USD.
    Dla każdego BASE_ID i condition powstaje dokładnie jeden wiersz.
    Ignoruje inne wartości condition oraz inne waluty.
    """
    lego_sets_csv = os.path.join(clean_dir, "lego_sets.csv")
    data_dir = os.path.join(clean_dir, "data")
    training_csv = os.path.join(clean_dir, "lego_training_set.csv")

    training_rows = []

    valid_conditions = {"New", "Used"}  # tylko te dwie

    with open(lego_sets_csv, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        headers = reader.fieldnames
        training_headers = headers + ["condition", "median_price"]

        for row in reader:
            base_id = row["Base_ID"]
            data_file = os.path.join(data_dir, f"lego-{base_id}.csv")
            if not os.path.isfile(data_file):
                continue

            # słownik condition -> lista cen w USD
            condition_prices = {}

            with open(data_file, newline='', encoding='utf-8') as f:
                data_reader = csv.DictReader(f)
                for data_row in data_reader:
                    condition = data_row.get("condition", "").strip().title()
                    currency = data_row.get("currency", "").strip().upper()
                    if condition not in valid_conditions or currency != "USD":
                        continue  # ignorujemy niepasujące wiersze

                    price_str = data_row.get("price", "").strip()
                    if not price_str:
                        continue
                    try:
                        price = float(price_str)
                    except ValueError:
                        continue

                    if condition not in condition_prices:
                        condition_prices[condition] = []
                    condition_prices[condition].append(price)

            # Tworzymy dokładnie jeden wiersz dla każdej condition
            for cond, prices in condition_prices.items():
                if prices:  # jeśli są jakiekolwiek ceny w USD
                    median_price = statistics.median(prices)
                    new_row = dict(row)  # kopiujemy kolumny z lego_sets.csv
                    new_row["condition"] = cond
                    new_row["median_price"] = median_price
                    training_rows.append(new_row)

    # zapis do lego_training_set.csv
    with open(training_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=training_headers)
        writer.writeheader()
        writer.writerows(training_rows)

    print(f"Utworzono {len(training_rows)} wierszy w {training_csv}.")