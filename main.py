import os
from dotenv import load_dotenv
from pymongo import MongoClient
from datetime import date

load_dotenv()
uri = os.getenv("MONGO_URI")

if uri is None:
    print("Greška: nema MONGO_URI u .env fajlu.")
    exit()

client = MongoClient(uri)
db = client["kuvar"]
recepti = db["recepti"]      


def dodaj_recept():
    print("\n--- Novi recept ---\n\n")
    naziv = input("Naziv: ")
    kategorija = input("Kategorija (dorucak/rucak/vecera/desert): ")
    vreme_min = int(input("Vreme pripreme u minutima je: "))

    sastojci = []
    print("Unesi sastojke i klikni Enter za kraj:")
    while True:
        ime = input("  Sastojak: ")
        if ime == "":
            break
        kolicina = float(input("  Količina: "))
        jedinica = input("  Jedinica mere (g, ml, kom...): ")
        sastojci.append({"naziv": ime, "kolicina": kolicina, "jedinica": jedinica})

    koraci = []
    print("Unesi korake pripreme i klikni Enter za kraj:")
    while True:
        korak = input(f"  Korak {len(koraci) + 1}: ")
        if korak == "":
            break
        koraci.append(korak)

    tagovi_tekst = input("Tagovi (odvojeni zarezom): ")
    tagovi = []
    for t in tagovi_tekst.split(","):
        t = t.strip()
        if t != "":
            tagovi.append(t)

    recept = {
        "naziv": naziv,
        "kategorija": kategorija,
        "vreme_min": vreme_min,
        "sastojci": sastojci,
        "koraci": koraci,
        "tagovi": tagovi,
        "ocene": [],
        "datum_dodavanja": date.today().isoformat(),
    }
    rezultat = recepti.insert_one(recept)
    print(f"Recept sačuvan! ID: {rezultat.inserted_id}")


def prikazi_sve():
    print("\n--- Svi recepti ---")
    if recepti.count_documents({}) == 0:
        print("Nema recepata.")
        return
    for r in recepti.find():
        print(f"- {r['naziv']} ({r.get('kategorija', '?')}, {r.get('vreme_min', '?')} min)")

def prikazi_jedan():
    naziv = input("Naziv recepta: ")
    r = recepti.find_one({"naziv": naziv})

    if r is None:
        print("Recept nije pronađen.")
        return

    print(f"\n=== {r['naziv']} ===")
    print(f"Kategorija: {r.get('kategorija', '?')}")
    print(f"Vreme pripreme: {r.get('vreme_min', '?')} min")

    print("\nSastojci:")
    for s in r.get("sastojci", []):
        print(f"  - {s['naziv']}: {s['kolicina']} {s['jedinica']}")

    print("\nPriprema:")
    for i, korak in enumerate(r.get("koraci", []), start=1):
        print(f"  {i}. {korak}")

    if r.get("tagovi"):
        print("\nTagovi: " + ", ".join(r["tagovi"]))

    print("\nProsek ocena: ")
    sve_ocene = r.get("ocene", [])
    if(len(sve_ocene)==0):
        print("\nNema ocena za ovaj recept.")
    else:
        prosecna=sum(sve_ocene)/len(sve_ocene)
        print(round(prosecna, 2))

def obrisi_jedan():
    naziv = input("Naziv recepta: ")
    r = recepti.find_one({"naziv": naziv})
    rezultat = recepti.delete_one({"naziv": naziv})

    if r is None:
        print("Recept nije pronađen preduzmi akciju ponovo.")
        return

    if rezultat.deleted_count == 0:
        print("Recept nije pronađen")
        return
    else:
        print("Recept obrisan.")
        return

def ocene_recepta():
    naziv = input("Naziv recepta: ")
    ocena = int(input("Ocena (1-10): "))

    if ocena < 1 or ocena > 10:
        print("Ocena mora biti od 1 do 10.")
        return

    rezultat = recepti.update_one(
            {"naziv": naziv},
            {"$push": {"ocene": ocena}}
        )

    if rezultat.matched_count == 0:
        print("Recept nije pronađen.")
    else:
        print("Ocena je sačuvana.")

def izmeni_recept():
    naziv = input("Naziv recepta koji menjaš: ")
    r = recepti.find_one({"naziv": naziv})

    if r is None:
        print("Recept nije pronađen.")
        return

    print("Upiši novu vrednost ili samo Enter da ostane ista.")
    izmene = {}

    novi_naziv = input(f"Naziv [{r['naziv']}]: ")
    if novi_naziv != "":
        izmene["naziv"] = novi_naziv

    nova_kategorija = input(f"Kategorija [{r.get('kategorija', '')}]: ")
    if nova_kategorija != "":
        izmene["kategorija"] = nova_kategorija

    novo_vreme = input(f"Vreme u minutima [{r.get('vreme_min', '')}]: ")
    if novo_vreme != "":
        izmene["vreme_min"] = int(novo_vreme)

    if len(izmene) == 0:
        print("Ništa nije promenjeno.")
        return

    rezultat = recepti.update_one({"_id": r["_id"]}, {"$set": izmene})

    if rezultat.modified_count == 0:
        print("Unete vrednosti su iste kao postojeće, ništa nije promenjeno.")
    else:
        print("Recept izmenjen.")

def meni():
    while True:
        print("\n=== MOJ KUVAR ===")
        print("1. Dodaj recept")
        print("2. Prikaži sve recepte")
        print("3. Prikaži jedan recept")
        print("4. Obriši recept")
        print("5. Oceni recept")
        print("6. Izmeni recept")
        print("0. Izlaz")
        izbor = input("Izbor: ")

        if izbor == "1":
            dodaj_recept()
        elif izbor == "2":
            prikazi_sve()
        elif izbor == "3":
            prikazi_jedan()
        elif izbor == "4":
            obrisi_jedan()
        elif izbor == "5":
            ocene_recepta()
        elif izbor == "6":
            izmeni_recept()
        elif izbor == "0":
            print("Prijatno!")
            break
        else:
            print("Desila se greška!!!")


meni()