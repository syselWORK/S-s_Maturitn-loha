# databaze.py - ukladani hry "Cesta k milionu" do MySQL databaze
# Potrebujes: pip install mysql-connector-python
#
# Sem vypln svoje udaje k databazi:
NASTAVENI = {
    "host": "localhost",
    "port": 3306,
    "user": "ZDE_UZIVATEL",
    "password": "ZDE_HESLO",
    "database": "ZDE_NAZEV_DATABAZE",
}

import mysql.connector

# Sloupce, ktere se ukladaji (stejne nazvy jako ve hre)
SLOUPCE = ["penize", "motor", "tarif", "magnet", "nitro", "jizdy", "vyhral"]


def pripoj():
    return mysql.connector.connect(**NASTAVENI)


def vytvor_tabulku():
    """Vytvori tabulku pro hrace, pokud jeste neexistuje."""
    db = pripoj()
    kurzor = db.cursor()
    kurzor.execute("""
        CREATE TABLE IF NOT EXISTS hraci (
            id       INT AUTO_INCREMENT PRIMARY KEY,
            jmeno    VARCHAR(50) NOT NULL UNIQUE,
            penize   BIGINT  NOT NULL DEFAULT 0,
            motor    INT     NOT NULL DEFAULT 0,
            tarif    INT     NOT NULL DEFAULT 0,
            magnet   INT     NOT NULL DEFAULT 0,
            nitro    INT     NOT NULL DEFAULT 0,
            jizdy    INT     NOT NULL DEFAULT 0,
            vyhral   BOOLEAN NOT NULL DEFAULT FALSE,
            upraveno TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
    """)
    db.commit()
    kurzor.close()
    db.close()


def nacti(jmeno):
    """Vrati ulozenou hru hrace jako slovnik, nebo None kdyz hrac jeste neexistuje."""
    db = pripoj()
    kurzor = db.cursor(dictionary=True)
    kurzor.execute("SELECT " + ", ".join(SLOUPCE) + " FROM hraci WHERE jmeno = %s", (jmeno,))
    radek = kurzor.fetchone()
    kurzor.close()
    db.close()
    if radek:
        radek["vyhral"] = bool(radek["vyhral"])
    return radek


def uloz(jmeno, hra):
    """Ulozi hru. Kdyz hrac existuje, prepise jeho data, jinak ho vytvori."""
    db = pripoj()
    kurzor = db.cursor()
    hodnoty = [int(hra[s]) for s in SLOUPCE]
    kurzor.execute(
        "INSERT INTO hraci (jmeno, " + ", ".join(SLOUPCE) + ") "
        "VALUES (%s, " + ", ".join(["%s"] * len(SLOUPCE)) + ") "
        "ON DUPLICATE KEY UPDATE " + ", ".join(f"{s} = VALUES({s})" for s in SLOUPCE),
        [jmeno] + hodnoty,
    )
    db.commit()
    kurzor.close()
    db.close()


def zebricek(pocet=10):
    """Nejbohatsi hraci - kdybys chtel delat tabulku nejlepsich."""
    db = pripoj()
    kurzor = db.cursor()
    kurzor.execute("SELECT jmeno, penize FROM hraci ORDER BY penize DESC LIMIT %s", (pocet,))
    vysledek = kurzor.fetchall()
    kurzor.close()
    db.close()
    return vysledek
