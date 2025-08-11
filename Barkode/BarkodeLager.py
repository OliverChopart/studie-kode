# If you haven't installed the cv2 and pyzbar already, install the libraries: 
# pip install opencv-python
# pip install pyzbar

import cv2
from pyzbar import pyzbar
from flask import Flask, request, render_template, redirect, url_for
import psycopg2
from flask import url_for

app = Flask(__name__)
# barcode og barcode_data skal kunne være globale værdier, for at jeg kan bruge dem i andre funktioner en den de originalt er kaldt i 
barcode = None 
barcode_data = None 

@app.route("/")
def table_0():
    return render_template("StartSide.html")



@app.route('/scannetvare', methods=['GET', 'POST'])
def scan_vare():
    print("Funktion scan_vare startet")
    if request.method == 'POST':
        #print("POST-anmodning modtaget")
        barcode_data = main()  # Kører main() funktionen for at scanne stregkoden
        print(f"Scannet stregkode: {barcode_data}")
        if barcode_data:
            #print("Stregkode data modtaget, forsøger at oprette forbindelse til database")
            connection = None
            try:
                #connecter til databasen 
                connection = psycopg2.connect(user="postgres", password="Skywalker", host="127.0.0.1", port="5432", database="BarkodeLager")
                cursor = connection.cursor()
                print("Databaseforbindelse oprettet")
                # Sql query som vælger det produkt hvor stregkoden matcher overens. den fortæller at stregkoden er en string og stripper eventuelle blankefelter fra stregkoden
                cursor.execute('SELECT * FROM varelager WHERE stregkode_nr = %s', (str(barcode_data).strip(),))
                
                vare = cursor.fetchone()
                #printer bare resultatet af scanningen, altså stregkoden
                print(f"SQL forespørgsel udført. Resultat: {vare}")
                #hvis vare / stregkoden matcher overens med en stregkode i databasen sender den brugeren ind på OpdaterVare siden samt viser stregkoden 
                if vare:
                    print("Vare fundet, returnerer OpdaterVare.html")
                    return render_template('OpdaterVare.html', vare=vare, barcode=barcode_data)
                else:
                    #hvis den ikke finder et match i databasen, sender den brugeren hen til OpretProdukt siden, så det kan blive oprettet i databasen
                    print("Ingen vare fundet, returnerer OpretProdukt.html")
                    return redirect(url_for('table_1', stregkode_nr=barcode_data))
            except Exception as error:
                #printer fejlmeddelsen i terminalen i tilfælde af fejl
                print(f"Fejl ved scanning af vare: {error}")
                #hvis fejl, kommer vi bare tilbage til den standard ScanStregkode side
                return render_template('ScanStregkode.html', error_msg=f'Fejl ved scanning af vare: {error}')
            finally:
                if connection:
                    cursor.close()
                    connection.close()
        else:
            return render_template('ScanStregkode.html', error_msg='Ingen stregkode scannet')
    #hvis anmodningen ikke er en post, får vi denne fejl meddelse i terminalen 
    print("GET-anmodning modtaget eller ingen POST-data")
    return render_template('ScanStregkode.html')

#denne side bliver brugeren sendt hen, hvis stregkoden er kendt i databasen. Her kan brugeren opdatere antallet af varer på lager
@app.route('/OpdaterVare', methods=['GET', 'POST'])
def Opdater():
    message = None
    if request.method == 'POST':
        stregkode = request.form.get('stregkode')
        antal = request.form.get('antal')
        if stregkode and antal:
            try: 
                connection = psycopg2.connect(user="postgres", password="Skywalker", host="127.0.0.1", port="5432", database="BarkodeLager")
                cursor = connection.cursor()
                #sql query med opdatering af varerne i databasen 
                cursor.execute('UPDATE varelager SET antal = %s WHERE stregkode_nr = %s', (antal, stregkode))
                connection.commit()
                #hvis det lykkedes får brugeren denne meddelse på siden 
                message = "Varen blev opdateret!"
            except Exception as e:
                #hvis ikke det lykkedes får brugeren denne meddelse, samt fejlkoden
                message = f"Der opstod en fejl: {str(e)}"
            finally:
                if connection:
                    cursor.close()
                    connection.close()
        else:
            #hvis ikke både stregkode og antal er udfyldt får vi denne besked 
            message = "Både stregkode og antal skal udfyldes."
    # render templaten og viser meddelsen
    return render_template('OpdaterVare.html', message=message)


@app.route("/startside", methods=["GET", "POST"])
def table_03():
    return render_template("StartSide.html")


def read_barcodes(frame):
    barcodes = pyzbar.decode(frame)
    barcode_data = None
    for barcode in barcodes:
        x, y, w, h = barcode.rect
        barcode_data = barcode.data.decode('utf-8')
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(frame, barcode_data, (x + 6, y - 6), font, 0.5, (255, 255, 255), 1)
        print(f"Barcode data: {barcode_data}")
    return frame, barcode_data

#selve scanningen af stregkoden. den tager et billede via telefonen, gemmer det til at kunne læse den og sletter den igen, så det ikke opfylder lagerplads
def main():
    camera = cv2.VideoCapture(0)
    ret, frame = camera.read()
    if ret:
        frame, barcode_data = read_barcodes(frame)
        cv2.imwrite('static/captured_image.jpg', frame)
        camera.release()
        return barcode_data
    camera.release()
    return None


@app.route("/opretprodukt", methods=["GET", "POST"])
def table_1():
    #modtager stregkoden fra ScanStregkode siden og gemmer det, så den automatisk allerede er inde på siden for brugeren 
    stregkode_nr = request.args.get('stregkode_nr', '')
    if request.method == "POST":
       
        connection = None
        try:
            connection = psycopg2.connect(user="postgres", password="Skywalker", host="127.0.0.1", port="5432", database="BarkodeLager")
            cursor = connection.cursor()

            #vi skal have produkt navn og antal af brugeren selv. stregkoden kommer stadig fra scanningen 
            produkt_navn = request.form['produkt_navn']
            stregkode_nr = request.form['stregkode_nr']
            antal = (request.form['antal'])

            sql_query = """INSERT INTO public.varelager (produkt_navn, stregkode_nr, antal) VALUES (%s, %s, %s)"""
            cursor.execute(sql_query, (produkt_navn, stregkode_nr, antal))
            
            connection.commit()

            print("Produktet blev oprettet!!!", print("her er stregkoden", {stregkode_nr}))
            return redirect("/")
        except (Exception, psycopg2.Error) as error:
            print("Fejl med at oprette produkt:", error)
        finally:
            if connection:
                cursor.close()
                connection.close()
                print("Forbindelse lukket.")
    return render_template("OpretProdukt.html", stregkode_nr=stregkode_nr)






if __name__ == '__main__':
    app.run(port=5000)
   






