from flask import Flask, request, render_template, jsonify
import psycopg2
import json
import pandas as pd

app = Flask(__name__)

def Lagerhentning():
    try:
        connection = psycopg2.connect(
            user="postgres",
            password="Skywalker",
            host="127.0.0.1",
            port="5432",
            database="BarkodeLager"
        )
        cursor = connection.cursor()
        print("Databaseforbindelse oprettet")

        # SQL query som vælger alle produkter fra varelager tabellen
        cursor.execute('SELECT produkt_id, produkt_navn, stregkode_nr, antal FROM public.varelager')
        lager = cursor.fetchall()

        if lager:
            print(lager)
            return lager
        else:
            print("Ingen varer fundet i lageret")
            return None

    except Exception as error:
        print(f"Fejl ved hentning af varer fra lager: {error}")
        return None

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()
        print("Databaseforbindelse lukket")

@app.route('/lager')
def vis_lager():
    lager_data = Lagerhentning()
    print(lager_data)
    skrivjson(lager_data)
    if lager_data:
        return jsonify(lager_data)
    else:
        return jsonify({"error": "Kunne ikke hente lagerdata"}), 500

def skrivjson(lager_data):
    json_file_path = 'Lagerfil.json'
    with open(json_file_path, 'w') as outfile:
        print(lager_data)
        json.dump(lager_data, outfile) 
        # laver 'connect' om til en variabel som kan blive kaldt i def insert 
    db_config = {
        'host': '127.0.0.1',
        'database': 'LagerModtagerVirksomhed',
        'user': 'postgres',
        'password': 'Skywalker'
    }
    insert_json_to_postgresql(json_file_path, db_config)

def insert_json_to_postgresql(json_file_path, db_config):
    with open(json_file_path, 'r') as file:
        json_data = json.load(file)

    df = pd.DataFrame(json_data, columns=["produkt_id", "produkt_navn", "stregkode_nr", "antal"])

    conn = psycopg2.connect(
        user=db_config['user'],
        password=db_config['password'],
        host=db_config['host'],
        port="5432",
        database=db_config['database']
    )

    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS produkter (
        produkt_id INTEGER PRIMARY KEY,
        produkt_navn TEXT,
        stregkode_nr TEXT,
        antal INTEGER
    )
    """)
    conn.commit()

# fortæller python at hvert 'linje' json filen er sit eget data element 
    for _, row in df.iterrows():
        cur.execute(
            """
            INSERT INTO produkter (produkt_id, produkt_navn, stregkode_nr, antal) 
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (produkt_id) DO NOTHING
            """,
            (row['produkt_id'], row['produkt_navn'], row['stregkode_nr'], row['antal'])
        )

    conn.commit()
    cur.close()
    conn.close()

if __name__ == '__main__':
    app.run(debug=True)