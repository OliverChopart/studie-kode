import requests
from datetime import datetime
import csv
import pandas as pd
from flask import Flask, send_file, render_template 
from matplotlib import use
use('Agg')
import matplotlib.pyplot as plt
import io 


#Var nødt til at lave mine ønskede inputs som globale værdier, og give det dens egen funktion for at de kunne bruges 
#De skal defineres før resten af scriptet kører, så vidt jeg forstår
#Det kan også godt laves som indput på selve hjemmesiden, men det er jeg for doven til at gøre 
Arbejdstimer = None
Dage_I_Ugen = None  

def indtast():
    global Arbejdstimer, Dage_I_Ugen
    Arbejdstimer = int(input("Hvor mange timer skal produktion køre?: "))
    Dage_I_Ugen = int(input("Hvor mange dage om ugen skal produktionen køre?: "))



app = Flask(__name__)

def Hentning():
    #finder dagens dato og ændrer det til korrekt format
    Now = datetime.now()
    Dato = Now.strftime("%Y/%m-%d")
    #Input i terminalen for at bestemme hvilket område
    while True: 
        #.upper() gør at mit input bliver til store bogstaver, så jeg både kan skrive 'dk1' og 'DK1' 
        Omraade = input("Vælg område:").upper()
        if Omraade in ["DK1", "DK2"]:
            # stopper if løkken, så resten af koden kan fortsætte. Den stopper KUN hvis den modtager enten 'DK1' eller '3DK2'
            break 
        else: 
            print("ugyldigt område. Vælg enten DK1 eller DK2")

    Url = f"https://www.elprisenligenu.dk/api/v1/prices/{Dato}_{Omraade}.json"
    Results = requests.get(Url)

    if Results.status_code == 200:
        daglig_pris = Results.json()
        filnavn = r"/Users/oliverchopart/Desktop/VENV/WS/El_Priser/static/images/elpris24.csv"
        #gemmer filen med data 
        with open(filnavn, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["time", "DKK_per_kWh"])
            for pris_data in daglig_pris:
                writer.writerow([pris_data['time_end'], pris_data['DKK_per_kWh']])
        #der er f foran "" som gør det muligt at kalde variabler inde i print sætningen 
        print(f"Data for {Omraade} er gemt i {filnavn}")
    else:
        print(f"Kunne ikke hente dataen: {Results.status_code}")

@app.route('/')
def Graf():
    #laver grafen med matplotlib 
    try:
        df = pd.read_csv('/Users/oliverchopart/Desktop/VENV/WS/El_Priser/static/images/elpris24.csv', sep=',')
        df = df.dropna()
        omkostninger = Beregn_El_Omkostninger(df)
        Elpriser = df.groupby('time')['DKK_per_kWh'].sum().reset_index()

        fig, ax = plt.subplots(figsize=(10, 8))
        Elpriser.plot(kind='bar', x='time', y='DKK_per_kWh', ax=ax)
        #ændrer x aksens værdi navne til rigtig tid, fremfor det format det var i før som var ulæseligt 
        new_labels = [datetime.strptime(t, '%Y-%m-%dT%H:%M:%S%z').strftime('%H:%M') for t in Elpriser['time']]
        ax.set_xticks(range(len(new_labels)))
        ax.set_xticklabels(new_labels, rotation=45)

        plt.xlabel("Tidspunkt")
        plt.ylabel("Pris (DKK per kWh)")
        plt.legend(["DKK_per_kWh"])
        plt.title('Elpriser de sidste 24 timer')
       #gemmer grafen lokalt 
        plt.savefig('/Users/oliverchopart/Desktop/VENV/WS/El_Priser/static/images/elpris_graf.png')
        plt.close(fig)
        #render den html template som viser grafen, samt viser omkostningerne 
        return render_template("elpriser.html", omkostninger=omkostninger)
    except Exception as e:
        return f"Der opstod en fejl: {e}"

def Beregn_El_Omkostninger(df):
    global Arbejdstimer, Dage_I_Ugen
    
    Time_løn = 124 
    Arbejds_Timer_Dag = Arbejdstimer  # Bruger den globale variabel, men den bliver ændret til 'lokal?' her tror jeg 
    Arbejdsdage = Dage_I_Ugen  # Bruger den globale variabel, men den bliver ændret til 'lokal?' her tror jeg 
    Uge_Løn = Time_løn * Arbejds_Timer_Dag * Arbejdsdage
    Drift_forbrug = 230
    Rensning_forbrug = 540 
    Total_kW = Drift_forbrug + Rensning_forbrug
    #print(Arbejds_Timer_Dag)
    billigste_omkostning = float('inf')
    billigste_starttid = None
    #starter en løkke som kun tager 3 tal i streg, da det skal være de 3 billigste sammenhængene timer 
    for i in range(len(df) - 2):
        #'i' er et indeks, så hvis i er 0, tager den 0,1,2 og kører igennem for resten af dataframet 
        periode = df.iloc[i:i+3]
        #gennemsnittet
        samlet_omkostning = periode['DKK_per_kWh'].sum() * Total_kW / 3
        # tjekker om den nuværende 3 timer er billigere end den billigste, kører alle 3-timers sekvenser igennem 
        if samlet_omkostning < billigste_omkostning:
            billigste_omkostning = samlet_omkostning
            billigste_starttid = periode.iloc[0]['time']
    # ændrer starttidspunket af perioden til et læseligt format, fremfor det som det var fra elpriserligenu.dk
    starttid_formateret = datetime.strptime(billigste_starttid, '%Y-%m-%dT%H:%M:%S%z').strftime('%H:%M')
    #lægger omkostningerne sammen 
    Omkostning_Ialt = billigste_omkostning + Uge_Løn
    # samler resultaterne af def: omkostninger i et dictionary, så det nemmere kan blive kaldt i html filen og derved vises på hjemmesiden. Kunne nok også godt gemmes som csv
    #lokalt på maskinen, men nu prøvede jeg at gøre det sådan her 
    return {
        "starttid": starttid_formateret,
        "billigste_omkostning": billigste_omkostning,
        "lønomkostning": Uge_Løn,
        "samlet_omkostning": Omkostning_Ialt
    }

if __name__ == '__main__':
    #indtast funktionen skal kaldes før hentning, ellers virker det ikke da i en del af hentningen kalder den def omkostninger funktionen. Indtast værdierne skal defineres først.
    indtast()
    Hentning()
    app.run(port=5000)