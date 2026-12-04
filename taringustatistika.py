import random
import pandas as pd
import matplotlib.pyplot as plt
import os
from fractions import Fraction

CSV_FAIL = "täringuveeretuse_tulemused.csv"
TXT_FAIL = "täringuveeretuse_tulemused.txt"

def küsi_kooliaste():
    # Küsib millises kooliastmes õpilane õpib
    vastus = input("Kus sa õpid? (P – põhikoolis, G – gümnaasiumis): ").strip().upper()

    while vastus not in ("P", "G"):
        vastus = input("Vale valik! Palun sisesta P või G: ").strip().upper()

    return vastus

def koosta_koondtabel(tabel):
    # Leiab iga silmade arvu kogusageduse.
    sagedused = {}
    for veerg in tabel.columns:
        if veerg.startswith("Number "):
            silmade_arv = int(veerg.split()[1])
            sagedused[silmade_arv] = int(tabel[veerg].sum())

    return sagedused

def kuva_koondtabel(sagedused, fail=None):
    # Kuvab sagedustabeli (silmade arvu ja selle esinemise sagedust)
    print("Täringuvisete sagedustabel", file=fail)
    print("Silmade arv | Sagedus", file=fail)
    for silmade_arv, sagedus in sagedused.items():
        print(f"{silmade_arv:10} | {sagedus}", file=fail)
    print(f"Veeretusi kokku: {sum(sagedused.values())}", file=fail)
    
def täringuveeretus(veeretused, tahke):
    # Simuleerib täringuviskeid ja loendab, mitu korda iga silmade arv esineb. Alguses on iga võimaliku tulemuse sagedus null.
    rida = {}
    for arv in range(1, tahke + 1):
        rida[f"Number {arv}"] = 0

    for _ in range(veeretused):
        vise = random.randint(1, tahke)
        rida[f"Number {vise}"] += 1

    tabel = pd.DataFrame([rida])

    try:
        tabel.to_csv(CSV_FAIL, index=False, encoding="utf-8")
    except PermissionError:
        print("CSV-faili ei saa salvestada. Kui fail on Excelis avatud, sulge see ja proovi uuesti.")
        return

    sagedused = koosta_koondtabel(tabel)
    with open(TXT_FAIL, "w", encoding="utf-8") as fail:
        kuva_koondtabel(sagedused, fail)

    kuva_koondtabel(sagedused)
    print("Tulemused on salvestatud.")
    
def loe_tulemused():
    # Loeb viimase simulatsiooni CSV-failist.
    try:
        return pd.read_csv(CSV_FAIL, encoding="utf-8")
    except FileNotFoundError:
        print("Tulemuste faili ei leitud. Tee esmalt täringuveeretus.")
    except pd.errors.EmptyDataError:
        print("Tulemuste fail on tühi. Tee uus täringuveeretus.")
    return None

def küsi_arv(küsimus):
    # Küsib õpilaselt vastuse
    vastus = input(küsimus)

    while True:
        try:
            return float(vastus.replace(",", "."))
        except ValueError:
            vastus = input("Palun sisesta arv, näiteks 2 või 2,5: ")
            
def kontrolli_vastust(küsimus, õige_vastus, valem, arvutuskäik):
    # Õpilane saab kolm katset: pärast teist viga kuvame valemi ja pärast kolmandat lahenduse.
    # Ümardab lähima sajandikuni. Arvu 5 korral ümardab üles.
    sajandikud = int(õige_vastus * 100 + Fraction(1, 2))
    ümardatud_vastus = sajandikud / 100
    for katse in range(1, 4):
        vastus = küsi_arv(küsimus)

        if vastus == ümardatud_vastus:
            print("Õige!")
            return

        if katse == 1:
            print("Vale vastus, proovi veel.")
        elif katse == 2:
            print("Vale vastus. Kasuta valemit ja proovi veel.")
            print(valem)
        else:
            print("Vaatame arvutuskäiku.")
            print(arvutuskäik)
            print(f"Õige vastus sajandikeni ümardatult on {ümardatud_vastus:.2f}.")

def testi_teadmisi(kooliaste, sagedused):
    # Testib õpilase teadmisi
    kuva_koondtabel(sagedused)
    veeretusi_kokku = sum(sagedused.values())

    # Koostab keskmise arvutuskäigu tabeli tegelikest väärtustest.
    silmade_summa = 0
    korrutised = []

    for arv, sagedus in sagedused.items():
        silmade_summa += arv * sagedus
        korrutised.append(f"{arv} × {sagedus}")

    keskmine = Fraction(silmade_summa, veeretusi_kokku)
    lugeja = " + ".join(korrutised)

    kontrolli_vastust(
        "Leia aritmeetiline keskmine. Ümarda sajandikeni: ",
        keskmine,
        "Keskmine = (väärtuse ja sageduse korrutiste summa) / veeretuste arv.",
        f"Keskmine = ({lugeja}) / {veeretusi_kokku} "
        f"= {silmade_summa}/{veeretusi_kokku}."
    )

    if kooliaste == "G":
        # Murruna antud keskmine aitab vältida vahepealset ümardamist.
        print(f"\nDispersiooni ülesandes kasuta täpset keskmist "
              f"{silmade_summa}/{veeretusi_kokku}.")

        ruuthälvete_summa = 0
        liikmed = []

        for arv, sagedus in sagedused.items():
            ruuthälvete_summa += sagedus * (arv - keskmine) ** 2
            liikmed.append(
                f"{sagedus} × ({arv} − {silmade_summa}/{veeretusi_kokku})²"
            )

        dispersioon = ruuthälvete_summa / veeretusi_kokku
        lugeja = " + ".join(liikmed)

        kontrolli_vastust(
            "Leia dispersioon. Ümarda sajandikeni: ",
            dispersioon,
            "Dispersioon = Σ[sagedus × (väärtus − keskmine)²] / veeretuste arv.",
            f"Dispersioon = ({lugeja}) / {veeretusi_kokku}."
        )
        võrdle_hajuvust()
            
def võrdle_hajuvust():
    # Lisaülesanne hajuvuse võrdlemise kohta
    print("\nVõrdlusülesanne: kaks seeriat kuuetahulise täringuga")
    print("Seeria A: 2, 3, 3, 3, 4")
    print("Seeria B: 1, 1, 3, 5, 5")
    print("Mõlema seeria aritmeetiline keskmine on 3.")

    for katse in range(1, 4):
        vastus = input("Kummas seerias on dispersioon suurem? (A/B): ").strip().upper()

        while vastus not in ("A", "B"):
            vastus = input("Palun sisesta A või B: ").strip().upper()

        if vastus == "B":
            print("Õige! B-seerias on neli tulemust keskmisest kahe silma kaugusel.")
            break

        if katse == 1:
            print("Vale vastus, proovi veel.")
        elif katse == 2:
            print("Vihje: dispersioon on ruuthälvete summa jagatud tulemuste arvuga.")
            print("Võrdle, kui kaugel on kummagi seeria tulemused arvust 3.")
        else:
            print("Õige vastus on B.")

    print("A-seeria dispersioon: (1 + 0 + 0 + 0 + 1) / 5 = 0,4")
    print("B-seeria dispersioon: (4 + 4 + 0 + 4 + 4) / 5 = 3,2")
    print("Keskmised on võrdsed, kuid B-seeria tulemused on rohkem hajunud.")
    
def näita_diagrammi(sagedused):
    # Iga tulp näitab, mitu korda vastav silmade arv esines.
    plt.figure()
    plt.bar(list(sagedused.keys()), list(sagedused.values()))
    plt.xticks(list(sagedused.keys()))
    plt.xlabel("Silmade arv")
    plt.ylabel("Sagedus")
    plt.title("Täringuvisete sagedused")
    plt.tight_layout()
    plt.show()

def küsi_täisarv(küsimus, miinimum):
    # Kontrollib, et sisestatud arv oleks täisarv.
    while True:
        try:
            arv = int(input(küsimus))
            if arv >= miinimum:
                return arv
            print(f"Palun sisesta vähemalt {miinimum}.")
        except ValueError:
            print("Palun sisesta täisarv.")
            
def alusta():
    # Peamine menüü
    kooliaste = küsi_kooliaste()
    valik = ""

    while valik != "5":
        print("\nVali tegevus:")
        print("1 - Veereta täringut")
        print("2 - Ava CSV-fail")
        print("3 - Näita sagedusdiagrammi")
        print("4 - Testi oma teadmisi")
        print("5 - Lõpeta")

        valik = input("Sisesta oma valik: ")
        
        if valik == "1":
            tahke = küsi_täisarv("Mitu tahku on täringul? ", 2)
            visked = küsi_täisarv("Mitu korda soovid täringut veeretada? ", 1)
            täringuveeretus(visked, tahke)

        elif valik == "2":
            try:
                os.startfile(CSV_FAIL)
            except FileNotFoundError:
                print("CSV-faili ei leitud. Tee esmalt täringuveeretus.")
            except OSError:
                print("Faili avamine ebaõnnestus. Kontrolli Windowsi CSV-failide vaikerakendust.")

        elif valik in ("3", "4"):
            tabel = loe_tulemused()
            if tabel is not None:
                sagedused = koosta_koondtabel(tabel)

                if valik == "3":
                    näita_diagrammi(sagedused)
                else:
                    testi_teadmisi(kooliaste, sagedused)

        elif valik == "5":
            print("Programm lõpetab töö. Head päeva!")
        else:
            print("Palun vali arv 1 kuni 5.")

alusta()
