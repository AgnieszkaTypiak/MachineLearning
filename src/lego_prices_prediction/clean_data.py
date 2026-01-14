import os
import csv

def clean_lego_data_by_name_contains(original_dir="data//original_data", clean_dir="data//clean_data"):
    """
    Tworzy przefiltrowaną wersję danych LEGO na podstawie dopasowania tytułu:
    - Plik lego-[BASE_ID].csv w original_data/data musi zawierać wiersz,
      którego 'title' zawiera w sobie name z lego_sets.csv (case-insensitive)
    - Niedozwolone słowa w name: XBOX, PS2, PS3, PS4, Video Games
    - BASE_ID jest pierwszą kolumną w clean_data/lego_sets.csv
    - Do clean_data/data kopiowane są tylko wiersze z dopasowanym tytułem
    """
    original_data_dir = os.path.join(original_dir, "data")
    clean_data_dir = os.path.join(clean_dir, "data")

    os.makedirs(clean_dir, exist_ok=True)
    os.makedirs(clean_data_dir, exist_ok=True)

    forbidden_words = ["XBOX", "PS2", "PS3", "PS4", "Video Games"]

    original_csv = os.path.join(original_dir, "lego_sets.csv")
    clean_csv = os.path.join(clean_dir, "lego_sets.csv")

    filtered_rows = []
    base_id_files = {}  # mapa BASE_ID -> ścieżka do pliku

    # Tworzymy mapę BASE_ID -> plik
    for f in os.listdir(original_data_dir):
        if f.startswith("lego-") and f.endswith(".csv"):
            base_id = f[5:-4]  # wyciągamy BASE_ID z nazwy pliku
            base_id_files[base_id] = os.path.join(original_data_dir, f)

    with open(original_csv, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        headers = reader.fieldnames
        # Base_ID na pierwszym miejscu
        headers = ["Base_ID"] + [h for h in headers if h != "Base_ID"]

        for row in reader:
            base_id = row["Base_ID"]
            name = row["name"]

            # pomijamy niedozwolone słowa
            if any(word.lower() in name.lower() for word in forbidden_words):
                continue

            # sprawdzamy, czy plik istnieje
            if base_id in base_id_files:
                original_file_path = base_id_files[base_id]
                matched_rows = []

                # wczytujemy oryginalny plik i filtrujemy po tytule zawierającym name
                with open(original_file_path, newline='', encoding='utf-8') as f:
                    data_reader = csv.DictReader(f)
                    data_headers = data_reader.fieldnames
                    for data_row in data_reader:
                        if "title" in data_row and name.lower() in data_row["title"].lower():
                            matched_rows.append(data_row)

                # jeśli znaleziono przynajmniej jeden dopasowany wiersz, kopiujemy
                if matched_rows:
                    # Base_ID na początku wiersza
                    ordered_row = {"Base_ID": row["Base_ID"]}
                    for h in headers:
                        if h != "Base_ID":
                            ordered_row[h] = row[h]
                    filtered_rows.append(ordered_row)

                    # zapisujemy tylko dopasowane wiersze do clean_data/data/lego-[base_id].csv
                    clean_file_path = os.path.join(clean_data_dir, f"lego-{base_id}.csv")
                    with open(clean_file_path, 'w', newline='', encoding='utf-8') as f_out:
                        writer = csv.DictWriter(f_out, fieldnames=data_headers)
                        writer.writeheader()
                        writer.writerows(matched_rows)

    # zapisujemy clean_data/lego_sets.csv
    with open(clean_csv, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        writer.writerows(filtered_rows)

    print(f"Przetworzono {len(filtered_rows)} zestawów.")