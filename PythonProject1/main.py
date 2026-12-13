import sqlite3
import datetime
import hashlib
import os
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from streamlit_option_menu import option_menu
from fpdf import FPDF

DB_NAME = "contabilitate.db"

# ==========================================
# 0. CONFIGURARE PAGINĂ & ENTERPRISE UI CSS
# ==========================================
st.set_page_config(
    page_title="ContaPro ERP • Sistem Financiar-Contabil",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

def aplica_enterprise_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header[data-testid="stHeader"] {
            background: rgba(248, 250, 252, 0.8);
            backdrop-filter: blur(8px);
        }

        .stApp {
            background-color: #F1F5F9;
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0B1120 0%, #0F172A 100%);
            border-right: 1px solid #1E293B;
        }
        section[data-testid="stSidebar"] .block-container {
            padding-top: 1.5rem;
        }

        .brand-box {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 0.75rem 1rem;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            margin-bottom: 1rem;
        }
        .brand-icon {
            width: 38px;
            height: 38px;
            background: linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%);
            border-radius: 9px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            color: white;
            font-weight: 700;
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.35);
        }
        .brand-title {
            color: #F8FAFC;
            font-weight: 700;
            font-size: 1.05rem;
            line-height: 1.2;
        }
        .brand-sub {
            color: #94A3B8;
            font-size: 0.72rem;
            font-weight: 500;
        }

        .user-pill {
            background: rgba(37, 99, 235, 0.15);
            border: 1px solid rgba(59, 130, 246, 0.3);
            color: #E2E8F0;
            padding: 0.5rem 0.85rem;
            border-radius: 9px;
            font-size: 0.8rem;
            margin-bottom: 1rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .top-banner {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.25rem 1.75rem;
            margin-bottom: 1.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        .top-banner-title {
            font-size: 1.35rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0;
        }
        .top-banner-desc {
            font-size: 0.85rem;
            color: #64748B;
            margin: 0.2rem 0 0 0;
        }
        .status-badge {
            background-color: #EFF6FF;
            color: #1D4ED8;
            border: 1px solid #BFDBFE;
            padding: 0.35rem 0.85rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }

        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.2rem 1.35rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.07);
        }
        .kpi-label {
            font-size: 0.8rem;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-bottom: 0.45rem;
        }
        .kpi-value {
            font-size: 1.55rem;
            font-weight: 700;
            color: #0F172A;
            margin-bottom: 0.3rem;
        }
        .kpi-sub {
            font-size: 0.78rem;
            font-weight: 500;
        }

        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border-radius: 14px !important;
            border: 1px solid #E2E8F0 !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
            padding: 0.5rem;
        }

        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #1E40AF 0%, #2563EB 100%);
            color: white;
            border: none;
            border-radius: 9px;
            padding: 0.55rem 1.35rem;
            font-weight: 600;
            font-size: 0.88rem;
            box-shadow: 0 2px 6px rgba(37, 99, 235, 0.25);
        }
        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 100%);
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35);
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: #E2E8F0;
            padding: 4px;
            border-radius: 10px;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            padding: 8px 16px;
            font-weight: 600;
            font-size: 0.85rem;
        }
        .stTabs [aria-selected="true"] {
            background-color: #FFFFFF !important;
            color: #1E40AF !important;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }
        </style>
    """, unsafe_allow_html=True)

aplica_enterprise_css()

# ==========================================
# 1. BAZĂ DE DATE, SECURITATE & PLAN CONTURI
# ==========================================
def get_connection():
    return sqlite3.connect(DB_NAME)

def hash_parola(parola, salt=None):
    if salt is None:
        salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac("sha256", parola.encode("utf-8"), salt.encode("utf-8"), 100000)
    return f"{salt}${dk.hex()}"

def verifica_parola(parola_introdusa, hash_salvat):
    try:
        salt, _ = hash_salvat.split("$")
        return hash_parola(parola_introdusa, salt) == hash_salvat
    except Exception:
        return False

def init_db():
    conn = get_connection()
    c = conn.cursor()

    # Tabel Utilizatori
    c.execute("""
        CREATE TABLE IF NOT EXISTS utilizatori (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            nume_complet TEXT NOT NULL,
            parola_hash TEXT NOT NULL,
            data_creare TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS conturi (
            simbol TEXT PRIMARY KEY,
            denumire TEXT NOT NULL,
            tip TEXT NOT NULL,
            categorie TEXT NOT NULL,
            sold_initial_d REAL DEFAULT 0.0,
            sold_initial_c REAL DEFAULT 0.0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS parteneri (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cod TEXT UNIQUE NOT NULL,
            denumire TEXT NOT NULL,
            cui TEXT NOT NULL,
            tip TEXT NOT NULL,
            tara TEXT DEFAULT 'RO',
            cont_analitic TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS note_contabile (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            tip_document TEXT NOT NULL,
            numar_document TEXT NOT NULL,
            partener_id INTEGER,
            explicatie TEXT,
            FOREIGN KEY (partener_id) REFERENCES parteneri(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS inregistrari (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nota_id INTEGER NOT NULL,
            cont_debitor TEXT NOT NULL,
            cont_creditor TEXT NOT NULL,
            suma REAL NOT NULL,
            FOREIGN KEY (nota_id) REFERENCES note_contabile(id),
            FOREIGN KEY (cont_debitor) REFERENCES conturi(simbol),
            FOREIGN KEY (cont_creditor) REFERENCES conturi(simbol)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS mijloace_fixe (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nr_inventar TEXT UNIQUE NOT NULL,
            denumire TEXT NOT NULL,
            cont_imobilizare TEXT NOT NULL,
            cont_amortizare TEXT NOT NULL,
            data_achizitie TEXT NOT NULL,
            valoare_intrare REAL NOT NULL,
            durata_luni INTEGER NOT NULL,
            amortizare_cumulata REAL DEFAULT 0.0
        )
    """)

    # Tabel Post-Calcul Costuri Productie
    c.execute("""
        CREATE TABLE IF NOT EXISTS post_calcul (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            nr_comanda TEXT UNIQUE NOT NULL,
            produs TEXT NOT NULL,
            cantitate REAL NOT NULL,
            cost_materii_prime REAL NOT NULL,
            cost_manopera REAL NOT NULL,
            cost_indirecte REAL NOT NULL,
            cost_total REAL NOT NULL,
            cost_unitar REAL NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            modul TEXT NOT NULL,
            actiune TEXT NOT NULL,
            detalii TEXT NOT NULL
        )
    """)

    c.execute("SELECT COUNT(*) FROM conturi")
    if c.fetchone()[0] == 0:
        plan_conturi = [
            ("1011", "Capital subscris nevărsat", "P", "Financiar"),
            ("1012", "Capital subscris vărsat", "P", "Financiar"),
            ("1041", "Prime de emisiune", "P", "Financiar"),
            ("105", "Rezerve din reevaluare", "P", "Financiar"),
            ("1061", "Rezerve legale", "P", "Financiar"),
            ("1068", "Alte rezerve", "P", "Financiar"),
            ("1171", "Rezultatul reportat", "B", "Financiar"),
            ("121", "Profit sau pierdere", "B", "Financiar"),
            ("129", "Repartizarea profitului", "A", "Financiar"),
            ("1511", "Provizioane pentru litigii", "P", "Financiar"),
            ("1621", "Credite bancare pe termen lung", "P", "Financiar"),
            ("167", "Alte împrumuturi și datorii asimilate", "P", "Financiar"),
            ("201", "Cheltuieli de constituire", "A", "Financiar"),
            ("205", "Concesiuni, brevete, licențe, mărci comerciale", "A", "Financiar"),
            ("208", "Alte imobilizări necorporale", "A", "Financiar"),
            ("2111", "Terenuri", "A", "Financiar"),
            ("2112", "Amenajări de terenuri", "A", "Financiar"),
            ("212", "Construcții", "A", "Financiar"),
            ("2131", "Echipamente tehnologice (mașini, utilaje)", "A", "Financiar"),
            ("2132", "Aparate și instalații de măsurare și control", "A", "Financiar"),
            ("2133", "Mijloace de transport", "A", "Financiar"),
            ("214", "Mobilier, aparatură birotică, echipamente protecție", "A", "Financiar"),
            ("231", "Imobilizări corporale în curs de execuție", "A", "Financiar"),
            ("2805", "Amortizarea concesiunilor, brevetelor, licențelor", "P", "Financiar"),
            ("2808", "Amortizarea altor imobilizări necorporale", "P", "Financiar"),
            ("2811", "Amortizarea amenajărilor de terenuri", "P", "Financiar"),
            ("2812", "Amortizarea construcțiilor", "P", "Financiar"),
            ("2813", "Amortizarea instalațiilor și mijloacelor de transport", "P", "Financiar"),
            ("2814", "Amortizarea altor imobilizări corporale", "P", "Financiar"),
            ("301", "Materii prime", "A", "Financiar"),
            ("3021", "Materiale auxiliare", "A", "Financiar"),
            ("3022", "Combustibili", "A", "Financiar"),
            ("3024", "Piese de schimb", "A", "Financiar"),
            ("3028", "Alte materiale consumabile", "A", "Financiar"),
            ("303", "Materiale de natura obiectelor de inventar", "A", "Financiar"),
            ("331", "Produse în curs de execuție", "A", "Financiar"),
            ("341", "Semifabricate", "A", "Financiar"),
            ("345", "Produse finite", "A", "Financiar"),
            ("371", "Mărfuri", "A", "Financiar"),
            ("378", "Diferențe de preț la mărfuri", "B", "Financiar"),
            ("381", "Ambalaje", "A", "Financiar"),
            ("401", "Furnizori", "P", "Financiar"),
            ("404", "Furnizori de imobilizări", "P", "Financiar"),
            ("408", "Furnizori - facturi nesosite", "P", "Financiar"),
            ("4091", "Furnizori - debitori", "A", "Financiar"),
            ("4111", "Clienți", "A", "Financiar"),
            ("4118", "Clienți incerți sau în litigiu", "A", "Financiar"),
            ("418", "Clienți - facturi de întocmit", "A", "Financiar"),
            ("419", "Clienți - creditori", "P", "Financiar"),
            ("421", "Personal - salarii datorate", "P", "Financiar"),
            ("425", "Avansuri acordate personalului", "A", "Financiar"),
            ("4315", "Contribuția de asigurări sociale (CAS 25%)", "P", "Financiar"),
            ("4316", "Contribuția de asigurări sociale de sănătate (CASS 10%)", "P", "Financiar"),
            ("436", "Contribuția asiguratorie pentru muncă (CAM 2.25%)", "P", "Financiar"),
            ("4411", "Impozitul pe profit", "P", "Financiar"),
            ("4418", "Impozitul pe venit (microîntreprinderi)", "P", "Financiar"),
            ("4423", "TVA de plată", "P", "Financiar"),
            ("4424", "TVA de recuperat", "A", "Financiar"),
            ("4426", "TVA deductibilă", "A", "Financiar"),
            ("4427", "TVA colectată", "P", "Financiar"),
            ("4428", "TVA neexigibilă", "B", "Financiar"),
            ("444", "Impozitul pe venituri de natura salariilor (10%)", "P", "Financiar"),
            ("446", "Alte impozite, taxe și vărsăminte asimilate", "P", "Financiar"),
            ("4551", "Acționari / asociați - conturi curente", "P", "Financiar"),
            ("457", "Dividende de plată", "P", "Financiar"),
            ("461", "Debitori diverși", "A", "Financiar"),
            ("462", "Creditori diverși", "P", "Financiar"),
            ("471", "Cheltuieli înregistrate în avans", "A", "Financiar"),
            ("472", "Venituri înregistrate în avans", "P", "Financiar"),
            ("5121", "Conturi la bănci în lei", "A", "Financiar"),
            ("5124", "Conturi la bănci în valută", "A", "Financiar"),
            ("5125", "Sume în curs de decontare", "A", "Financiar"),
            ("5191", "Credite bancare pe termen scurt", "P", "Financiar"),
            ("5311", "Casa în lei", "A", "Financiar"),
            ("5314", "Casa în valută", "A", "Financiar"),
            ("542", "Avansuri de trezorerie", "A", "Financiar"),
            ("581", "Viramente interne", "B", "Financiar"),
            ("601", "Cheltuieli cu materiile prime", "A", "Financiar"),
            ("6021", "Cheltuieli cu materialele auxiliare", "A", "Financiar"),
            ("6022", "Cheltuieli privind combustibilii", "A", "Financiar"),
            ("603", "Cheltuieli privind obiectele de inventar", "A", "Financiar"),
            ("604", "Cheltuieli privind materialele nestocate", "A", "Financiar"),
            ("605", "Cheltuieli privind energia și apa", "A", "Financiar"),
            ("607", "Cheltuieli privind mărfurile", "A", "Financiar"),
            ("611", "Cheltuieli cu întreținerea și reparațiile", "A", "Financiar"),
            ("612", "Cheltuieli cu redevențele și chiriile", "A", "Financiar"),
            ("613", "Cheltuieli cu primele de asigurare", "A", "Financiar"),
            ("622", "Cheltuieli privind comisioanele și onorariile", "A", "Financiar"),
            ("623", "Cheltuieli de protocol, reclamă și publicitate", "A", "Financiar"),
            ("624", "Cheltuieli cu transportul de bunuri și personal", "A", "Financiar"),
            ("626", "Cheltuieli poștale și taxe de telecomunicații", "A", "Financiar"),
            ("627", "Cheltuieli cu serviciile bancare", "A", "Financiar"),
            ("628", "Alte cheltuieli cu serviciile executate de terți", "A", "Financiar"),
            ("635", "Cheltuieli cu alte impozite și taxe", "A", "Financiar"),
            ("641", "Cheltuieli cu salariile personalului", "A", "Financiar"),
            ("646", "Cheltuieli privind CAM", "A", "Financiar"),
            ("6588", "Alte cheltuieli de exploatare", "A", "Financiar"),
            ("665", "Cheltuieli din diferențe de curs valutar", "A", "Financiar"),
            ("666", "Cheltuieli privind dobânzile", "A", "Financiar"),
            ("6811", "Cheltuieli de exploatare privind amortizarea imobilizărilor", "A", "Financiar"),
            ("691", "Cheltuieli cu impozitul pe profit", "A", "Financiar"),
            ("698", "Cheltuieli cu impozitul pe venit (micro)", "A", "Financiar"),
            ("7015", "Venituri din vânzarea produselor finite", "P", "Financiar"),
            ("704", "Venituri din servicii prestate", "P", "Financiar"),
            ("706", "Venituri din redevențe și chirii", "P", "Financiar"),
            ("707", "Venituri din vânzarea mărfurilor", "P", "Financiar"),
            ("708", "Venituri din activități diverse", "P", "Financiar"),
            ("711", "Venituri aferente costurilor stocurilor de produse", "B", "Financiar"),
            ("7588", "Alte venituri din exploatare", "P", "Financiar"),
            ("765", "Venituri din diferențe de curs valutar", "P", "Financiar"),
            ("766", "Venituri din dobânzi", "P", "Financiar"),
            ("8011", "Giruri și garanții acordate", "A", "Financiar"),
            ("8033", "Valori materiale primite în custodie", "A", "Financiar"),
            ("891", "Bilanț de deschidere", "B", "Financiar"),
            ("892", "Bilanț de închidere", "B", "Financiar"),
            ("901", "Decontări interne privind cheltuielile", "P", "Gestiune"),
            ("902", "Decontări interne privind producția obținută", "B", "Gestiune"),
            ("903", "Decontări interne privind diferențele de preț", "B", "Gestiune"),
            ("921", "Cheltuielile activității de bază", "A", "Gestiune"),
            ("922", "Cheltuielile activităților auxiliare", "A", "Gestiune"),
            ("923", "Cheltuieli indirecte de producție", "A", "Gestiune"),
            ("924", "Cheltuieli generale de administrație", "A", "Gestiune"),
            ("925", "Cheltuieli de desfacere", "A", "Gestiune"),
            ("931", "Costul producției obținute", "A", "Gestiune"),
            ("933", "Costul producției în curs de execuție", "A", "Gestiune"),
        ]
        c.executemany(
            "INSERT INTO conturi (simbol, denumire, tip, categorie) VALUES (?, ?, ?, ?)",
            plan_conturi
        )

    conn.commit()
    conn.close()

init_db()

# ==========================================
# 2. AUTENTIFICARE & CREARE CONT UTILIZATOR
# ==========================================
if "autentificat" not in st.session_state:
    st.session_state["autentificat"] = False
    st.session_state["user"] = None
    st.session_state["nume_complet"] = None

def ecran_autentificare():
    st.markdown("<div style='height: 30px;'></div>", unsafe_allow_html=True)
    _, col_centru, _ = st.columns([1, 1.3, 1])

    with col_centru:
        st.markdown("""
            <div style="text-align: center; margin-bottom: 1.5rem;">
                <div style="display: inline-flex; width: 52px; height: 52px; background: linear-gradient(135deg, #2563EB, #1E3A8A); border-radius: 14px; align-items: center; justify-content: center; color: white; font-size: 1.6rem; font-weight: 700; box-shadow: 0 6px 16px rgba(37,99,235,0.3); margin-bottom: 0.75rem;">C</div>
                <h2 style="margin: 0; color: #0F172A; font-weight: 700;">ContaPro ERP Cloud</h2>
                <p style="color: #64748B; font-size: 0.9rem; margin-top: 0.25rem;">Sistem Integrat de Contabilitate Financiară, Gestiune & Post-Calcul</p>
            </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            tab_login, tab_register = st.tabs(["🔐 Autentificare", "✨ Creează Cont Nou"])

            with tab_login:
                with st.form("form_login"):
                    user_in = st.text_input("Nume utilizator (Username)", placeholder="ex: contabil.sef")
                    pass_in = st.text_input("Parolă", type="password", placeholder="••••••••")
                    btn_login = st.form_submit_button("Intră în Aplicație", type="primary", use_container_width=True)

                    if btn_login:
                        if not user_in or not pass_in:
                            st.error("Completează atât username-ul, cât și parola.")
                        else:
                            conn = get_connection()
                            cur = conn.cursor()
                            cur.execute("SELECT nume_complet, parola_hash FROM utilizatori WHERE username = ?", (user_in.strip().lower(),))
                            row = cur.fetchone()
                            conn.close()

                            if row and verifica_parola(pass_in, row[1]):
                                st.session_state["autentificat"] = True
                                st.session_state["user"] = user_in.strip().lower()
                                st.session_state["nume_complet"] = row[0]
                                st.rerun()
                            else:
                                st.error("Username sau parolă incorectă.")

            with tab_register:
                with st.form("form_register"):
                    nume_nou = st.text_input("Nume complet / Denumire Firmă", placeholder="ex: Elena Popescu / SC Expert Cont SRL")
                    user_nou = st.text_input("Alege un Username", placeholder="ex: elena.popescu")
                    pass_nou1 = st.text_input("Parolă nouă (minim 6 caractere)", type="password")
                    pass_nou2 = st.text_input("Confirmă parola", type="password")
                    btn_reg = st.form_submit_button("Creează Contul", type="primary", use_container_width=True)

                    if btn_reg:
                        if not nume_nou or not user_nou or not pass_nou1:
                            st.error("Toate câmpurile sunt obligatorii.")
                        elif len(pass_nou1) < 6:
                            st.error("Parola trebuie să aibă cel puțin 6 caractere.")
                        elif pass_nou1 != pass_nou2:
                            st.error("Parolele introduse nu coincid.")
                        else:
                            conn = get_connection()
                            cur = conn.cursor()
                            try:
                                cur.execute(
                                    "INSERT INTO utilizatori (username, nume_complet, parola_hash, data_creare) VALUES (?, ?, ?, ?)",
                                    (user_nou.strip().lower(), nume_nou.strip(), hash_parola(pass_nou1), datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                                )
                                conn.commit()
                                st.success("Contul a fost creat cu succes! Te poți autentifica acum din tab-ul **Autentificare**.")
                            except sqlite3.IntegrityError:
                                st.error("Acest username este deja folosit. Alege altul.")
                            finally:
                                conn.close()

if not st.session_state["autentificat"]:
    ecran_autentificare()
    st.stop()

# ==========================================
# 3. FUNCȚII UTILITARE & LOGGING
# ==========================================
def log_actiune(modul, actiune, detalii):
    conn = get_connection()
    c = conn.cursor()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    utilizator = st.session_state.get("user", "sistem")
    c.execute(
        "INSERT INTO audit_log (timestamp, modul, actiune, detalii) VALUES (?, ?, ?, ?)",
        (ts, modul, f"[{utilizator}] {actiune}", detalii)
    )
    conn.commit()
    conn.close()

def salveaza_nota_contabila(data, tip_doc, nr_doc, explicatie, linii, partener_id=None, modul="Note Contabile"):
    if not linii:
        return False, "Adăugați cel puțin o linie contabilă."

    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO note_contabile (data, tip_document, numar_document, partener_id, explicatie) VALUES (?, ?, ?, ?, ?)",
            (str(data), tip_doc, nr_doc, partener_id, explicatie)
        )
        nota_id = c.lastrowid

        detalii_linii = []
        for deb, cred, suma in linii:
            if suma <= 0:
                raise ValueError("Suma trebuie să fie mai mare decât 0.")
            c.execute(
                "INSERT INTO inregistrari (nota_id, cont_debitor, cont_creditor, suma) VALUES (?, ?, ?, ?)",
                (nota_id, deb, cred, round(float(suma), 2))
            )
            detalii_linii.append(f"{deb}={cred}: {suma:.2f}")

        conn.commit()
        log_actiune(modul, f"Înregistrare {tip_doc}", f"Nr. {nr_doc} | {explicatie} | " + "; ".join(detalii_linii))
        return True, f"Documentul {tip_doc} nr. {nr_doc} a fost înregistrat cu succes!"
    except Exception as e:
        conn.rollback()
        return False, f"Eroare la salvare: {e}"
    finally:
        conn.close()

def elimina_diacritice(text):
    inlocuiri = {"ă": "a", "Ă": "A", "â": "a", "Â": "A", "î": "i", "Î": "I", "ș": "s", "Ș": "S", "ț": "t", "Ț": "T"}
    for k, v in inlocuiri.items():
        text = text.replace(k, v)
    return text

def genereaza_pdf_document(titlu, nr_doc, data, partener, cui_partener, linii_tabel, total_fara_tva, total_tva):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 15)
    pdf.cell(0, 10, elimina_diacritice(f"{titlu} Nr. {nr_doc}"), ln=True, align="C")

    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 7, elimina_diacritice(f"Data: {data}"), ln=True)
    pdf.cell(0, 7, elimina_diacritice(f"Partener: {partener} | CUI: {cui_partener}"), ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 10)
    pdf.cell(70, 8, "Articol", 1)
    pdf.cell(20, 8, "UM", 1, align="C")
    pdf.cell(30, 8, "Cantitate", 1, align="R")
    pdf.cell(35, 8, "Pret Unitar", 1, align="R")
    pdf.cell(35, 8, "Valoare", 1, align="R")
    pdf.ln()

    pdf.set_font("Arial", "", 10)
    for item in linii_tabel:
        pdf.cell(70, 8, elimina_diacritice(item["denumire"]), 1)
        pdf.cell(20, 8, elimina_diacritice(item["um"]), 1, align="C")
        pdf.cell(30, 8, f"{item['cant']:.2f}", 1, align="R")
        pdf.cell(35, 8, f"{item['pret']:.2f}", 1, align="R")
        pdf.cell(35, 8, f"{item['valoare']:.2f}", 1, align="R")
        pdf.ln()

    pdf.ln(5)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, f"Total fara TVA: {total_fara_tva:.2f} RON", ln=True, align="R")
    pdf.cell(0, 7, f"TVA: {total_tva:.2f} RON", ln=True, align="R")
    pdf.cell(0, 7, f"TOTAL: {(total_fara_tva + total_tva):.2f} RON", ln=True, align="R")

    return bytes(pdf.output())

def randeaza_header(titlu, descriere, badge="OMFP 1802/2014 • Activ"):
    st.markdown(f"""
        <div class="top-banner">
            <div>
                <div class="top-banner-title">{titlu}</div>
                <div class="top-banner-desc">{descriere}</div>
            </div>
            <div class="status-badge">● {badge}</div>
        </div>
    """, unsafe_allow_html=True)

def randeaza_kpi(col, titlu, valoare, subtext, culoare_accent="#2563EB", culoare_sub="#64748B"):
    col.markdown(f"""
        <div class="kpi-card" style="border-top: 4px solid {culoare_accent};">
            <div class="kpi-label">{titlu}</div>
            <div class="kpi-value">{valoare}</div>
            <div class="kpi-sub" style="color: {culoare_sub};">{subtext}</div>
        </div>
    """, unsafe_allow_html=True)

# ==========================================
# 4. NAVIGARE ENTERPRISE (SIDEBAR)
# ==========================================
with st.sidebar:
    st.markdown("""
        <div class="brand-box">
            <div class="brand-icon">C</div>
            <div>
                <div class="brand-title">ContaPro ERP</div>
                <div class="brand-sub">Suite Financiar & Fiscal</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
        <div class="user-pill">
            <span>👤 <b>{st.session_state['nume_complet']}</b></span>
            <span style="color:#60A5FA; font-size:0.7rem;">ONLINE</span>
        </div>
    """, unsafe_allow_html=True)

    meniu = option_menu(
        menu_title=None,
        options=[
            "Dashboard Financiar",
            "Note Contabile",
            "Post Calcul",
            "Recepție & NIR",
            "Facturare Clienți",
            "Parteneri (C & F)",
            "Fișe Analitice",
            "Balanță Sintetică",
            "Mijloace Fixe",
            "Declarații ANAF",
            "Plan de Conturi",
            "Jurnal & Audit"
        ],
        icons=[
            "grid-1x2-fill",
            "journal-text",
            "calculator-fill",
            "box-seam-fill",
            "receipt-cutoff",
            "people-fill",
            "file-earmark-spreadsheet-fill",
            "scale",
            "building-fill",
            "bank2",
            "book-half",
            "shield-check"
        ],
        default_index=0,
        styles={
            "container": {
                "padding": "6px !important",
                "background-color": "#0F172A",
                "border-radius": "10px",
            },
            "icon": {
                "color": "#60A5FA",
                "font-size": "15px",
            },
            "nav-link": {
                "font-size": "13.5px",
                "text-align": "left",
                "margin": "3px 0px",
                "padding": "9px 13px",
                "border-radius": "8px",
                "color": "#F8FAFC",
                "background-color": "#0F172A",
                "font-weight": "500",
                "--hover-color": "#1E293B",
            },
            "nav-link-selected": {
                "background-color": "#2563EB",
                "color": "#FFFFFF",
                "font-weight": "600",
            },
        }
    )

    st.markdown("---")
    if st.button("🚪 Deconectare (Logout)", use_container_width=True):
        st.session_state["autentificat"] = False
        st.session_state["user"] = None
        st.session_state["nume_complet"] = None
        st.rerun()

conn = get_connection()
df_conturi = pd.read_sql("SELECT * FROM conturi ORDER BY simbol", conn)
lista_simboluri = [f"{r['simbol']} - {r['denumire']} ({r['categorie']})" for _, r in df_conturi.iterrows()]
map_simboluri = {f"{r['simbol']} - {r['denumire']} ({r['categorie']})": r['simbol'] for _, r in df_conturi.iterrows()}

# ==========================================
# MODUL 0: DASHBOARD FINANCIAR
# ==========================================
if meniu == "Dashboard Financiar":
    randeaza_header(
        "Dashboard Financiar & Operațional",
        "Vizualizare consolidată a performanței financiare, lichidităților și soldurilor partenerilor",
        f"Exercițiu {datetime.date.today().year}"
    )

    df_all = pd.read_sql("SELECT cont_debitor, cont_creditor, suma FROM inregistrari", conn)

    venituri = df_all[df_all["cont_creditor"].str.startswith("7")]["suma"].sum()
    cheltuieli = df_all[df_all["cont_debitor"].str.startswith("6")]["suma"].sum()
    profit_brut = venituri - cheltuieli

    trezorerie_d = df_all[df_all["cont_debitor"].str.startswith(("512", "531"))]["suma"].sum()
    trezorerie_c = df_all[df_all["cont_creditor"].str.startswith(("512", "531"))]["suma"].sum()
    sold_trezorerie = trezorerie_d - trezorerie_c

    creante_d = df_all[df_all["cont_debitor"].str.startswith("411")]["suma"].sum()
    creante_c = df_all[df_all["cont_creditor"].str.startswith("411")]["suma"].sum()
    sold_clienti = creante_d - creante_c

    datorii_c = df_all[df_all["cont_creditor"].str.startswith(("401", "404"))]["suma"].sum()
    datorii_d = df_all[df_all["cont_debitor"].str.startswith(("401", "404"))]["suma"].sum()
    sold_furnizori = datorii_c - datorii_d

    c1, c2, c3 = st.columns(3)
    randeaza_kpi(c1, "Total Venituri (Clasa 7)", f"{venituri:,.2f} RON", "Rulaj creditor conturi venituri", "#10B981", "#059669")
    randeaza_kpi(c2, "Total Cheltuieli (Clasa 6)", f"{cheltuieli:,.2f} RON", "Rulaj debitor conturi cheltuieli", "#F59E0B", "#D97706")
    randeaza_kpi(
        c3, "Rezultat Brut (Profit / Pierdere)", f"{profit_brut:,.2f} RON",
        "Profit operațional curent" if profit_brut >= 0 else "Pierdere operațională curentă",
        "#2563EB" if profit_brut >= 0 else "#EF4444",
        "#2563EB" if profit_brut >= 0 else "#DC2626"
    )

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    c4, c5, c6 = st.columns(3)
    randeaza_kpi(c4, "Disponibil Casă & Bancă", f"{sold_trezorerie:,.2f} RON", "Conturi 5121 & 5311", "#0EA5E9")
    randeaza_kpi(c5, "Creanțe Clienți (4111)", f"{sold_clienti:,.2f} RON", "Facturi neîncasate", "#6366F1")
    randeaza_kpi(c6, "Datorii Furnizori (401 / 404)", f"{sold_furnizori:,.2f} RON", "Facturi de achitat", "#EC4899")

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    col_g1, col_g2 = st.columns([1.15, 1])

    with col_g1:
        with st.container(border=True):
            st.markdown("#### Analiză Comparativă Rezultat")
            fig_bar = go.Figure(data=[
                go.Bar(
                    name="Venituri", x=["Venituri (Clasa 7)"], y=[venituri],
                    marker_color="#10B981", text=[f"{venituri:,.0f} RON"], textposition="auto"
                ),
                go.Bar(
                    name="Cheltuieli", x=["Cheltuieli (Clasa 6)"], y=[cheltuieli],
                    marker_color="#F59E0B", text=[f"{cheltuieli:,.0f} RON"], textposition="auto"
                ),
                go.Bar(
                    name="Rezultat Brut", x=["Rezultat Brut"], y=[max(0.0, profit_brut)],
                    marker_color="#2563EB", text=[f"{profit_brut:,.0f} RON"], textposition="auto"
                )
            ])
            fig_bar.update_layout(
                height=310, margin=dict(l=10, r=10, t=20, b=10),
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                showlegend=False, yaxis=dict(gridcolor="#F1F5F9")
            )
            st.plotly_chart(fig_bar, use_container_width=True)

    with col_g2:
        with st.container(border=True):
            st.markdown("#### Ultimele Operațiuni în Jurnal")
            df_recent = pd.read_sql("""
                SELECT nc.data AS Data, nc.tip_document || ' ' || nc.numar_document AS Document,
                       i.cont_debitor || ' = ' || i.cont_creditor AS Formula, i.suma AS Suma
                FROM inregistrari i
                JOIN note_contabile nc ON i.nota_id = nc.id
                ORDER BY nc.id DESC, i.id DESC LIMIT 7
            """, conn)
            if not df_recent.empty:
                st.dataframe(df_recent, use_container_width=True, hide_index=True, height=275)
            else:
                st.info("Nu există încă înregistrări contabile.")

# ==========================================
# MODUL 1: NOTE CONTABILE
# ==========================================
elif meniu == "Note Contabile":
    randeaza_header("Note Contabile Diverse", "Înregistrare formule contabile în contabilitatea financiară (Clasele 1–8) și de gestiune (Clasa 9)", "Dublă Înregistrare")

    with st.container(border=True):
        col1, col2, col3 = st.columns(3)
        data_nc = col1.date_input("Data document", datetime.date.today())
        nr_nc = col2.text_input("Număr Notă Contabilă", "NC-001")
        explicatie_nc = col3.text_input("Explicație operațiune", "Înregistrare operațiune contabilă")

        st.markdown("---")
        c1, c2, c3 = st.columns([2, 2, 1])
        cont_d = c1.selectbox("Cont Debitor (Debit)", lista_simboluri)
        cont_c = c2.selectbox("Cont Creditor (Credit)", lista_simboluri, index=1)
        suma_nc = c3.number_input("Sumă (RON)", min_value=0.01, step=10.0)

        if st.button("Înregistrează Formula Contabilă", type="primary"):
            simbol_d = map_simboluri[cont_d]
            simbol_c = map_simboluri[cont_c]
            if simbol_d == simbol_c:
                st.error("Contul debitor nu poate fi identic cu contul creditor!")
            else:
                ok, msg = salveaza_nota_contabila(
                    data_nc, "NC", nr_nc, explicatie_nc, [(simbol_d, simbol_c, suma_nc)], modul="Note Contabile"
                )
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

# ==========================================
# MODUL NOU: POST CALCUL (COSTURI PRODUCTIE)
# ==========================================
elif meniu == "Post Calcul":
    randeaza_header(
        "Post-Calcul & Calculația Costurilor de Producție",
        "Determinarea costului efectiv pe comandă/produs, repartizarea cheltuielilor indirecte și închiderea Clasei 9",
        "Contabilitate de Gestiune"
    )

    with st.container(border=True):
        st.markdown("#### 1. Calculație Post-Calcul pe Comandă / Lot de Producție")
        c1, c2, c3, c4 = st.columns(4)
        data_pc = c1.date_input("Data închiderii comenzii", datetime.date.today())
        nr_cmd = c2.text_input("Nr. Comandă / Lot", "CMD-001")
        produs_pc = c3.text_input("Denumire Produs Finit", "Produs Finit A")
        cant_pc = c4.number_input("Cantitate obținută (buc/kg)", min_value=1.0, value=100.0)

        st.markdown("---")
        col_ch1, col_ch2, col_ch3 = st.columns(3)
        cost_mp = col_ch1.number_input("Cheltuieli directe materii prime (921) [RON]", min_value=0.0, value=2500.0, step=100.0)
        cost_man = col_ch2.number_input("Cheltuieli directe manoperă & contribuții (921) [RON]", min_value=0.0, value=1500.0, step=100.0)
        cost_ind = col_ch3.number_input("Cheltuieli indirecte repartizate (923) [RON]", min_value=0.0, value=800.0, step=50.0)

        cost_direct_total = round(cost_mp + cost_man, 2)
        cost_efectiv_total = round(cost_direct_total + cost_ind, 2)
        cost_unitar = round(cost_efectiv_total / cant_pc, 4)

        k1, k2, k3 = st.columns(3)
        k1.metric("Cost Direct Total (921)", f"{cost_direct_total:,.2f} RON")
        k2.metric("Cost Efectiv Total Producție (931)", f"{cost_efectiv_total:,.2f} RON")
        k3.metric("Cost Unitar Efectiv", f"{cost_unitar:,.4f} RON / u.m.")

        st.info(
            f"**Note contabile generate automat la validare:**\n"
            f"- Gestiune: `921 = 901` ({cost_direct_total:.2f} RON) | `923 = 901` ({cost_ind:.2f} RON) | `931 = 902` ({cost_efectiv_total:.2f} RON) | `902 = 921/923` ({cost_efectiv_total:.2f} RON)\n"
            f"- Financiar (recepție producție finită la cost efectiv): `345 = 711` ({cost_efectiv_total:.2f} RON)"
        )

        if st.button("✅ Validează Post-Calcul & Contabilizează", type="primary"):
            if cost_efectiv_total <= 0:
                st.error("Costul total al producției trebuie să fie mai mare decât 0.")
            else:
                try:
                    cur = conn.cursor()
                    cur.execute("""
                        INSERT INTO post_calcul (data, nr_comanda, produs, cantitate, cost_materii_prime, cost_manopera, cost_indirecte, cost_total, cost_unitar)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (str(data_pc), nr_cmd, produs_pc, cant_pc, cost_mp, cost_man, cost_ind, cost_efectiv_total, cost_unitar))
                    conn.commit()

                    linii_pc = []
                    if cost_direct_total > 0:
                        linii_pc.append(("921", "901", cost_direct_total))
                    if cost_ind > 0:
                        linii_pc.append(("923", "901", cost_ind))
                    linii_pc.append(("931", "902", cost_efectiv_total))
                    if cost_direct_total > 0:
                        linii_pc.append(("902", "921", cost_direct_total))
                    if cost_ind > 0:
                        linii_pc.append(("902", "923", cost_ind))
                    linii_pc.append(("345", "711", cost_efectiv_total))

                    ok, msg = salveaza_nota_contabila(
                        data_pc, "Post-Calcul", nr_cmd,
                        f"Post-calcul {produs_pc} ({cant_pc} u.m. x {cost_unitar:.2f} RON)",
                        linii_pc, modul="Post Calcul"
                    )
                    if ok:
                        st.success(f"Comanda **{nr_cmd}** a fost închisă! Cost unitar efectiv: **{cost_unitar:.4f} RON**.")
                    else:
                        st.error(msg)
                except Exception as e:
                    conn.rollback()
                    st.error(f"Eroare la salvarea post-calculului: {e}")

    with st.container(border=True):
        st.markdown("#### 2. Istoric Calculații Costuri Efective (Post-Calcul)")
        df_pc = pd.read_sql("""
            SELECT data AS Data, nr_comanda AS Comanda, produs AS Produs, cantitate AS Cantitate,
                   cost_materii_prime AS Materii_Prime, cost_manopera AS Manopera, cost_indirecte AS Indirecte,
                   cost_total AS Cost_Total_RON, cost_unitar AS Cost_Unitar_RON
            FROM post_calcul ORDER BY id DESC
        """, conn)
        if not df_pc.empty:
            st.dataframe(df_pc, use_container_width=True, hide_index=True)
        else:
            st.info("Nu există încă calculații de post-calcul înregistrate.")

# ==========================================
# MODUL 2: RECEPTIE & NIR
# ==========================================
elif meniu == "Recepție & NIR":
    randeaza_header("Notă de Intrare Recepție (NIR)", "Recepție stocuri de la furnizori, generare document PDF și contabilizare automată", "Gestiune Stocuri")

    df_furn = pd.read_sql("SELECT * FROM parteneri WHERE tip='Furnizor'", conn)
    if df_furn.empty:
        st.warning("Nu există furnizori înregistrați. Adaugă mai întâi un furnizor în modulul **Parteneri (C & F)**.")
    else:
        with st.container(border=True):
            opt_furn = {f"{r['denumire']} (CUI: {r['cui']}) [{r['cont_analitic']}]": r for _, r in df_furn.iterrows()}
            col1, col2, col3 = st.columns(3)
            data_nir = col1.date_input("Data NIR", datetime.date.today())
            nr_nir = col2.text_input("Număr NIR", "NIR-001")
            furn_ales_label = col3.selectbox("Furnizor", list(opt_furn.keys()))
            furn_row = opt_furn[furn_ales_label]

            c1, c2, c3, c4 = st.columns(4)
            articol = c1.text_input("Denumire articol", "Marfă A")
            um = c2.text_input("UM", "buc")
            cant = c3.number_input("Cantitate", min_value=1.0, value=10.0)
            pret = c4.number_input("Preț unitar fără TVA", min_value=0.1, value=50.0)

            col_c1, col_c2 = st.columns(2)
            cont_stoc = col_c1.selectbox("Cont stoc / cheltuială debitat", ["371", "301", "3021", "303", "604"])
            cota_tva = col_c2.selectbox("Cotă TVA (%)", [19, 9, 5, 0])

            val_fara_tva = round(cant * pret, 2)
            val_tva = round(val_fara_tva * (cota_tva / 100), 2)
            cont_furnizor = furn_row["cont_analitic"]

            st.info(f"Previzualizare formulă: **{cont_stoc} = {cont_furnizor}** ({val_fara_tva:.2f} RON) | **4426 = {cont_furnizor}** ({val_tva:.2f} RON)")

            if st.button("Salvează NIR & Generează PDF", type="primary"):
                linii = [(cont_stoc, cont_furnizor, val_fara_tva)]
                if val_tva > 0:
                    linii.append(("4426", cont_furnizor, val_tva))

                ok, msg = salveaza_nota_contabila(
                    data_nir, "NIR", nr_nir, f"NIR {articol} - {furn_row['denumire']}",
                    linii, partener_id=int(furn_row["id"]), modul="NIR"
                )
                if ok:
                    st.success(msg)
                    pdf_bytes = genereaza_pdf_document(
                        "NOTA DE INTRARE RECEPTIE (NIR)", nr_nir, data_nir, furn_row["denumire"], furn_row["cui"],
                        [{"denumire": articol, "um": um, "cant": cant, "pret": pret, "valoare": val_fara_tva}],
                        val_fara_tva, val_tva
                    )
                    st.download_button("Descarcă NIR (PDF)", data=pdf_bytes, file_name=f"{nr_nir}.pdf", mime="application/pdf")
                else:
                    st.error(msg)

# ==========================================
# MODUL 3: FACTURARE CLIENTI
# ==========================================
elif meniu == "Facturare Clienți":
    randeaza_header("Emitere Facturi Clienți", "Facturare bunuri/servicii, generare factură PDF și descărcare automată din gestiune", "Venituri & Creanțe")

    df_cli = pd.read_sql("SELECT * FROM parteneri WHERE tip='Client'", conn)
    if df_cli.empty:
        st.warning("Nu există clienți înregistrați. Adaugă mai întâi un client în modulul **Parteneri (C & F)**.")
    else:
        with st.container(border=True):
            opt_cli = {f"{r['denumire']} (CUI: {r['cui']}) [{r['cont_analitic']}]": r for _, r in df_cli.iterrows()}
            col1, col2, col3 = st.columns(3)
            data_fact = col1.date_input("Data Factură", datetime.date.today())
            nr_fact = col2.text_input("Număr Factură", "FACT-001")
            cli_ales_label = col3.selectbox("Client", list(opt_cli.keys()))
            cli_row = opt_cli[cli_ales_label]

            c1, c2, c3, c4 = st.columns(4)
            articol_f = c1.text_input("Produs / Serviciu", "Marfă A")
            um_f = c2.text_input("UM", "buc")
            cant_f = c3.number_input("Cantitate", min_value=1.0, value=5.0)
            pret_vanzare = c4.number_input("Preț vânzare fără TVA", min_value=0.1, value=80.0)

            col_v1, col_v2, col_v3 = st.columns(3)
            cont_venit = col_v1.selectbox("Cont venit creditat", ["707", "704", "7015", "706"])
            cota_tva_v = col_v2.selectbox("Cotă TVA vânzare (%)", [19, 9, 5, 0])
            cost_achizitie = col_v3.number_input("Cost achiziție unitar (0 pt. servicii)", min_value=0.0, value=50.0)

            val_vanzare = round(cant_f * pret_vanzare, 2)
            val_tva_col = round(val_vanzare * (cota_tva_v / 100), 2)
            val_descarcare = round(cant_f * cost_achizitie, 2)
            cont_client = cli_row["cont_analitic"]

            if st.button("Emite Factura & Contabilizează", type="primary"):
                linii = [(cont_client, cont_venit, val_vanzare)]
                if val_tva_col > 0:
                    linii.append((cont_client, "4427", val_tva_col))
                if val_descarcare > 0:
                    linii.append(("607", "371", val_descarcare))

                ok, msg = salveaza_nota_contabila(
                    data_fact, "Factura", nr_fact, f"Factură {articol_f} - {cli_row['denumire']}",
                    linii, partener_id=int(cli_row["id"]), modul="Facturare"
                )
                if ok:
                    st.success(msg)
                    pdf_bytes = genereaza_pdf_document(
                        "FACTURA FISCALA", nr_fact, data_fact, cli_row["denumire"], cli_row["cui"],
                        [{"denumire": articol_f, "um": um_f, "cant": cant_f, "pret": pret_vanzare, "valoare": val_vanzare}],
                        val_vanzare, val_tva_col
                    )
                    st.download_button("Descarcă Factura (PDF)", data=pdf_bytes, file_name=f"{nr_fact}.pdf", mime="application/pdf")
                else:
                    st.error(msg)

# ==========================================
# MODUL 4: PARTENERI
# ==========================================
elif meniu == "Parteneri (C & F)":
    randeaza_header("Nomenclator Clienți & Furnizori", "Gestionare parteneri comerciali cu alocare automată de conturi analitice (401.x / 4111.x)", "Analitice Terți")

    with st.container(border=True):
        with st.form("form_partener"):
            c1, c2, c3 = st.columns(3)
            tip_p = c1.selectbox("Tip Partener", ["Furnizor", "Client"])
            cod_p = c2.text_input("Cod intern (ex: F001 / C001)", "F001")
            denumire_p = c3.text_input("Denumire Firmă", "SC Exemplu SRL")

            c4, c5 = st.columns(2)
            cui_p = c4.text_input("CUI / CIF (ex: RO12345678)", "RO12345678")
            tara_p = c5.selectbox("Rezidență Fiscală (D390 / D394)", ["RO", "UE", "NON-UE"])

            if st.form_submit_button("Salvează Partener", type="primary"):
                simbol_baza = "401" if tip_p == "Furnizor" else "4111"
                cont_analitic = f"{simbol_baza}.{cod_p}"
                den_cont = f"{'Furnizor' if tip_p == 'Furnizor' else 'Client'} - {denumire_p}"
                tip_cont = "P" if tip_p == "Furnizor" else "A"

                try:
                    cur = conn.cursor()
                    cur.execute(
                        "INSERT INTO conturi (simbol, denumire, tip, categorie) VALUES (?, ?, ?, ?)",
                        (cont_analitic, den_cont, tip_cont, "Financiar")
                    )
                    cur.execute(
                        "INSERT INTO parteneri (cod, denumire, cui, tip, tara, cont_analitic) VALUES (?, ?, ?, ?, ?, ?)",
                        (cod_p, denumire_p, cui_p, tip_p, tara_p, cont_analitic)
                    )
                    conn.commit()
                    log_actiune("Parteneri", f"Adăugare {tip_p}", f"{denumire_p} ({cui_p}) -> Cont {cont_analitic}")
                    st.success(f"{tip_p}ul '{denumire_p}' a fost înregistrat cu contul **{cont_analitic}**!")
                except Exception as e:
                    conn.rollback()
                    st.error(f"Eroare la salvare partener: {e}")

    with st.container(border=True):
        df_part = pd.read_sql("SELECT tip AS Tip, cod AS Cod, denumire AS Denumire, cui AS CUI, tara AS Tara, cont_analitic AS Cont_Analitic FROM parteneri ORDER BY tip, cod", conn)
        st.dataframe(df_part, use_container_width=True, hide_index=True)

# ==========================================
# MODUL 5: FISE ANALITICE
# ==========================================
elif meniu == "Fișe Analitice":
    randeaza_header("Fișe de Cont, Client & Furnizor", "Interogare cronologică a rulajelor, conturilor corespondente și soldurilor cumulate", "Raportare Analitică")

    with st.container(border=True):
        tip_fisa = st.radio("Selectează tipul fișei:", ["Fișă de Cont (Orice cont)", "Fișă de Client", "Fișă de Furnizor"], horizontal=True)

        simbol_ales = None
        if tip_fisa == "Fișă de Cont (Orice cont)":
            cont_ales = st.selectbox("Selectează contul:", lista_simboluri)
            simbol_ales = map_simboluri[cont_ales]
        elif tip_fisa == "Fișă de Client":
            df_c = pd.read_sql("SELECT * FROM parteneri WHERE tip='Client'", conn)
            if not df_c.empty:
                opt = {f"{r['denumire']} ({r['cui']}) - {r['cont_analitic']}": r['cont_analitic'] for _, r in df_c.iterrows()}
                ales = st.selectbox("Selectează Clientul:", list(opt.keys()))
                simbol_ales = opt[ales]
            else:
                st.info("Nu există clienți înregistrați.")
        elif tip_fisa == "Fișă de Furnizor":
            df_f = pd.read_sql("SELECT * FROM parteneri WHERE tip='Furnizor'", conn)
            if not df_f.empty:
                opt = {f"{r['denumire']} ({r['cui']}) - {r['cont_analitic']}": r['cont_analitic'] for _, r in df_f.iterrows()}
                ales = st.selectbox("Selectează Furnizorul:", list(opt.keys()))
                simbol_ales = opt[ales]
            else:
                st.info("Nu există furnizori înregistrați.")

    if simbol_ales:
        row_c = df_conturi[df_conturi["simbol"] == simbol_ales].iloc[0]
        sold_init_d = float(row_c["sold_initial_d"])
        sold_init_c = float(row_c["sold_initial_c"])

        query = """
            SELECT 
                nc.data AS Data,
                nc.tip_document || ' ' || nc.numar_document AS Document,
                nc.explicatie AS Explicatie,
                CASE WHEN i.cont_debitor = ? THEN i.cont_creditor ELSE i.cont_debitor END AS Cont_Corespondent,
                CASE WHEN i.cont_debitor = ? THEN i.suma ELSE 0 END AS Debit,
                CASE WHEN i.cont_creditor = ? THEN i.suma ELSE 0 END AS Credit
            FROM inregistrari i
            JOIN note_contabile nc ON i.nota_id = nc.id
            WHERE i.cont_debitor = ? OR i.cont_creditor = ?
            ORDER BY nc.data, nc.id
        """
        df_fisa = pd.read_sql(query, conn, params=(simbol_ales, simbol_ales, simbol_ales, simbol_ales, simbol_ales))

        sold_initial_net = sold_init_d - sold_init_c
        tot_d = sold_init_d + (df_fisa["Debit"].sum() if not df_fisa.empty else 0.0)
        tot_c = sold_init_c + (df_fisa["Credit"].sum() if not df_fisa.empty else 0.0)
        sold_final = tot_d - tot_c

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Sold Inițial (D - C)", f"{sold_initial_net:,.2f} RON")
        c2.metric("Total Sume Debitoare", f"{tot_d:,.2f} RON")
        c3.metric("Total Sume Creditoare", f"{tot_c:,.2f} RON")
        tip_sold = "Debitor" if sold_final >= 0 else "Creditor"
        c4.metric(f"Sold Final ({tip_sold})", f"{abs(sold_final):,.2f} RON")

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            if not df_fisa.empty:
                df_fisa["Sold_Cumulat (D - C)"] = sold_initial_net + (df_fisa["Debit"] - df_fisa["Credit"]).cumsum()
                st.dataframe(df_fisa, use_container_width=True, hide_index=True)
            else:
                st.info("Nu există rulaje înregistrate în perioadă pe acest cont/partener.")

# ==========================================
# MODUL 6: BALANTA SINTETICA
# ==========================================
elif meniu == "Balanță Sintetică":
    randeaza_header("Balanță de Verificare Sintetică", "Situația centralizată a soldurilor inițiale, rulajelor perioadei și soldurilor finale", "Control Egalități")

    with st.expander("Setare Solduri Inițiale pe Conturi"):
        c1, c2, c3 = st.columns(3)
        cont_si = c1.selectbox("Cont", lista_simboluri, key="si_cont")
        si_d = c2.number_input("Sold Inițial Debitor", min_value=0.0, step=100.0)
        si_c = c3.number_input("Sold Inițial Creditor", min_value=0.0, step=100.0)
        if st.button("Actualizează Sold Inițial", type="primary"):
            simb = map_simboluri[cont_si]
            cur = conn.cursor()
            cur.execute("UPDATE conturi SET sold_initial_d=?, sold_initial_c=? WHERE simbol=?", (si_d, si_c, simb))
            conn.commit()
            log_actiune("Balanță", "Actualizare Sold Inițial", f"Cont {simb}: D={si_d}, C={si_c}")
            st.success(f"Soldul inițial pentru contul {simb} a fost actualizat!")
            st.rerun()

    with st.container(border=True):
        col_f1, col_f2 = st.columns(2)
        data_start = col_f1.date_input("De la data", datetime.date(datetime.date.today().year, 1, 1))
        data_end = col_f2.date_input("Până la data", datetime.date.today())

        df_c = pd.read_sql("SELECT * FROM conturi", conn)
        df_c["Sintetic"] = df_c["simbol"].apply(lambda x: x.split(".")[0])

        df_inreg = pd.read_sql("""
            SELECT i.cont_debitor, i.cont_creditor, i.suma
            FROM inregistrari i
            JOIN note_contabile nc ON i.nota_id = nc.id
            WHERE nc.data BETWEEN ? AND ?
        """, conn, params=(str(data_start), str(data_end)))

        if not df_inreg.empty:
            df_inreg["Sint_D"] = df_inreg["cont_debitor"].apply(lambda x: x.split(".")[0])
            df_inreg["Sint_C"] = df_inreg["cont_creditor"].apply(lambda x: x.split(".")[0])
            rulaj_d = df_inreg.groupby("Sint_D")["suma"].sum().to_dict()
            rulaj_c = df_inreg.groupby("Sint_C")["suma"].sum().to_dict()
        else:
            rulaj_d, rulaj_c = {}, {}

        si_grouped = df_c.groupby("Sintetic").agg({
            "denumire": "first",
            "sold_initial_d": "sum",
            "sold_initial_c": "sum"
        }).reset_index()

        rows_balanta = []
        for _, r in si_grouped.iterrows():
            s = r["Sintetic"]
            sid = float(r["sold_initial_d"])
            sic = float(r["sold_initial_c"])
            rd = float(rulaj_d.get(s, 0.0))
            rc = float(rulaj_c.get(s, 0.0))

            if sid == 0 and sic == 0 and rd == 0 and rc == 0:
                continue

            tot_d = sid + rd
            tot_c = sic + rc
            sfd = round(tot_d - tot_c, 2) if tot_d > tot_c else 0.0
            sfc = round(tot_c - tot_d, 2) if tot_c > tot_d else 0.0

            rows_balanta.append({
                "Cont": s,
                "Denumire Cont": r["denumire"],
                "Sold Inițial D": round(sid, 2),
                "Sold Inițial C": round(sic, 2),
                "Rulaj Debit": round(rd, 2),
                "Rulaj Credit": round(rc, 2),
                "Sold Final D": sfd,
                "Sold Final C": sfc
            })

        df_balanta = pd.DataFrame(rows_balanta)
        if not df_balanta.empty:
            st.dataframe(df_balanta, use_container_width=True, hide_index=True)

            totaluri = pd.DataFrame([{
                "Cont": "TOTAL",
                "Denumire Cont": "VERIFICARE EGALITĂȚI",
                "Sold Inițial D": df_balanta["Sold Inițial D"].sum(),
                "Sold Inițial C": df_balanta["Sold Inițial C"].sum(),
                "Rulaj Debit": df_balanta["Rulaj Debit"].sum(),
                "Rulaj Credit": df_balanta["Rulaj Credit"].sum(),
                "Sold Final D": df_balanta["Sold Final D"].sum(),
                "Sold Final C": df_balanta["Sold Final C"].sum(),
            }])
            st.table(totaluri)
        else:
            st.info("Nu există solduri inițiale sau rulaje înregistrate în intervalul selectat.")

# ==========================================
# MODUL 7: MIJLOACE FIXE
# ==========================================
elif meniu == "Mijloace Fixe":
    randeaza_header("Registru Mijloace Fixe & Amortizare", "Evidența imobilizărilor corporale/necorporale și calculul amortizării liniare lunare", "Clasa 2 & 6811")

    with st.container(border=True):
        with st.form("form_mf"):
            st.markdown("**Intrare Mijloc Fix Nou (21x = 404 + TVA 4426 = 404)**")
            c1, c2, c3 = st.columns(3)
            nr_inv = c1.text_input("Nr. Inventar", "MF-001")
            den_mf = c2.text_input("Denumire Mijloc Fix", "Laptop / Utilaj")
            data_ach = c3.date_input("Data punerii în funcțiune", datetime.date.today())

            c4, c5, c6, c7 = st.columns(4)
            cont_imob = c4.selectbox("Cont Imobilizare", ["212", "2131", "2132", "2133", "214", "205", "208"])
            val_intrare = c5.number_input("Valoare intrare fără TVA", min_value=2500.0, value=6000.0)
            durata_luni = c6.number_input("Durată normală (luni)", min_value=1, value=36)
            cota_tva_mf = c7.selectbox("TVA achiziție (%)", [19, 0])

            map_amortizare = {
                "205": "2805", "208": "2808",
                "212": "2812", "2131": "2813", "2132": "2813", "2133": "2813", "214": "2814"
            }

            if st.form_submit_button("Înregistrează Mijloc Fix", type="primary"):
                cont_am = map_amortizare.get(cont_imob, "2813")
                try:
                    cur = conn.cursor()
                    cur.execute("""
                        INSERT INTO mijloace_fixe (nr_inventar, denumire, cont_imobilizare, cont_amortizare, data_achizitie, valoare_intrare, durata_luni)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (nr_inv, den_mf, cont_imob, cont_am, str(data_ach), val_intrare, int(durata_luni)))
                    conn.commit()

                    linii_mf = [(cont_imob, "404", val_intrare)]
                    if cota_tva_mf > 0:
                        linii_mf.append(("4426", "404", round(val_intrare * cota_tva_mf / 100, 2)))
                    salveaza_nota_contabila(data_ach, "Achizitie MF", nr_inv, f"Intrare MF: {den_mf}", linii_mf, modul="Mijloace Fixe")
                    st.success(f"Mijlocul fix '{den_mf}' a fost adăugat în registru și contabilizat!")
                except Exception as e:
                    conn.rollback()
                    st.error(f"Eroare: {e}")

    with st.container(border=True):
        df_mf = pd.read_sql("SELECT * FROM mijloace_fixe", conn)
        if not df_mf.empty:
            df_mf["Amortizare_Lunara"] = (df_mf["valoare_intrare"] / df_mf["durata_luni"]).round(2)
            df_mf["Valoare_Ramasa"] = (df_mf["valoare_intrare"] - df_mf["amortizare_cumulata"]).round(2)
            st.dataframe(df_mf, use_container_width=True, hide_index=True)

            data_am = st.date_input("Data notei contabile de amortizare lunară", datetime.date.today())
            if st.button("Contabilizează Amortizarea Lunară (6811 = 281x)", type="primary"):
                linii_am = []
                cur = conn.cursor()
                for _, mf in df_mf.iterrows():
                    if mf["Valoare_Ramasa"] > 0:
                        rata = min(float(mf["Amortizare_Lunara"]), float(mf["Valoare_Ramasa"]))
                        linii_am.append(("6811", mf["cont_amortizare"], rata))
                        cur.execute(
                            "UPDATE mijloace_fixe SET amortizare_cumulata = amortizare_cumulata + ? WHERE id = ?",
                            (rata, int(mf["id"]))
                        )
                conn.commit()
                if linii_am:
                    ok, msg = salveaza_nota_contabila(
                        data_am, "Amortizare", f"AM-{data_am.strftime('%Y-%m')}",
                        f"Amortizare mijloace fixe luna {data_am.strftime('%m/%Y')}", linii_am, modul="Mijloace Fixe"
                    )
                    st.success(msg)
                    st.rerun()
                else:
                    st.info("Toate mijloacele fixe sunt integral amortizate.")
        else:
            st.info("Nu există mijloace fixe înregistrate.")

# ==========================================
# MODUL 8: DECLARATII ANAF
# ==========================================
elif meniu == "Declarații ANAF":
    randeaza_header("Modul Declarații Fiscale ANAF", "Calcul automat și înregistrare obligații fiscale pentru D100, D112, D300, D390 și D394", "Conformitate Fiscală")

    with st.container(border=True):
        col_d1, col_d2, col_d3 = st.columns(3)
        decl_aleasa = col_d1.selectbox("Selectează Declarația", [
            "D300 - Decont de TVA",
            "D394 - Declarație informativă națională (RO)",
            "D390 - Declarație recapitulativă intracomunitară (UE)",
            "D100 - Impozit pe profit / microîntreprindere",
            "D112 - Contribuții sociale și impozit salarii"
        ])
        d_start = col_d2.date_input("Început perioadă", datetime.date(datetime.date.today().year, datetime.date.today().month, 1))
        d_end = col_d3.date_input("Sfârșit perioadă", datetime.date.today())

    df_per = pd.read_sql("""
        SELECT nc.data, nc.tip_document, nc.numar_document, i.cont_debitor, i.cont_creditor, i.suma,
               p.denumire AS partener, p.cui, p.tara, p.tip AS tip_partener
        FROM inregistrari i
        JOIN note_contabile nc ON i.nota_id = nc.id
        LEFT JOIN parteneri p ON nc.partener_id = p.id
        WHERE nc.data BETWEEN ? AND ?
    """, conn, params=(str(d_start), str(d_end)))

    with st.container(border=True):
        if decl_aleasa.startswith("D300"):
            tva_colectata = df_per[df_per["cont_creditor"] == "4427"]["suma"].sum()
            tva_deductibila = df_per[df_per["cont_debitor"] == "4426"]["suma"].sum()
            baza_livrari = df_per[df_per["cont_creditor"].str.startswith("70")]["suma"].sum()
            baza_achizitii = df_per[df_per["cont_debitor"].str.startswith(("30", "37", "60", "21"))]["suma"].sum()
            diferenta = round(tva_colectata - tva_deductibila, 2)

            st.table(pd.DataFrame([
                {"Indicator D300": "Total bază impozabilă livrări / prestări", "Valoare (RON)": round(baza_livrari, 2)},
                {"Indicator D300": "Total TVA colectată (rulaj creditor 4427)", "Valoare (RON)": round(tva_colectata, 2)},
                {"Indicator D300": "Total bază impozabilă achiziții", "Valoare (RON)": round(baza_achizitii, 2)},
                {"Indicator D300": "Total TVA deductibilă (rulaj debitor 4426)", "Valoare (RON)": round(tva_deductibila, 2)},
                {"Indicator D300": "TVA de plată (4423)" if diferenta >= 0 else "TVA de recuperat (4424)", "Valoare (RON)": abs(diferenta)},
            ]))

            if diferenta != 0 and st.button("Înregistrează Regularizarea TVA (4427 / 4426)", type="primary"):
                linii_tva = []
                if tva_colectata > 0:
                    linii_tva.append(("4427", "4423" if diferenta >= 0 else "4424", tva_colectata))
                if tva_deductibila > 0:
                    linii_tva.append(("4423" if diferenta >= 0 else "4424", "4426", tva_deductibila))
                ok, msg = salveaza_nota_contabila(d_end, "D300", f"D300-{d_end.strftime('%Y-%m')}", "Regularizare TVA D300", linii_tva, modul="Declarații")
                st.success(msg)

        elif decl_aleasa.startswith("D394"):
            df_ro = df_per[df_per["tara"] == "RO"]
            if df_ro.empty:
                st.info("Nu există operațiuni cu parteneri din România (RO) în perioada selectată.")
            else:
                rez_394 = df_ro.groupby(["tip_partener", "cui", "partener"]).agg(
                    Nr_Operatiuni=("numar_document", "nunique"),
                    Total_Rulaj=("suma", "sum")
                ).reset_index()
                st.dataframe(rez_394, use_container_width=True, hide_index=True)

        elif decl_aleasa.startswith("D390"):
            df_ue = df_per[df_per["tara"] == "UE"]
            if df_ue.empty:
                st.info("Nu există operațiuni intracomunitare (parteneri UE) în perioada selectată.")
            else:
                rez_390 = df_ue.groupby(["tip_partener", "cui", "partener"]).agg(
                    Cod_Operatiune=("tip_partener", lambda x: "L (Livrare IC)" if x.iloc[0] == "Client" else "A (Achiziție IC)"),
                    Valoare_RON=("suma", "sum")
                ).reset_index()
                st.dataframe(rez_390, use_container_width=True, hide_index=True)

        elif decl_aleasa.startswith("D100"):
            venituri_7 = df_per[df_per["cont_creditor"].str.startswith("7")]["suma"].sum()
            cheltuieli_6 = df_per[df_per["cont_debitor"].str.startswith("6")]["suma"].sum()
            profit_brut = round(venituri_7 - cheltuieli_6, 2)

            regim = st.radio("Regim fiscal:", ["Impozit pe Profit (16%)", "Impozit Microîntreprindere (1%)", "Impozit Microîntreprindere (3%)"], horizontal=True)
            if "16%" in regim:
                baza = max(0.0, profit_brut)
                impozit = round(baza * 0.16, 2)
                cont_imp_ch, cont_imp_dat = "691", "4411"
            elif "1%" in regim:
                baza = venituri_7
                impozit = round(baza * 0.01, 2)
                cont_imp_ch, cont_imp_dat = "698", "4418"
            else:
                baza = venituri_7
                impozit = round(baza * 0.03, 2)
                cont_imp_ch, cont_imp_dat = "698", "4418"

            st.table(pd.DataFrame([
                {"Indicator D100": "Total Venituri (Clasa 7)", "Suma (RON)": round(venituri_7, 2)},
                {"Indicator D100": "Total Cheltuieli (Clasa 6)", "Suma (RON)": round(cheltuieli_6, 2)},
                {"Indicator D100": "Rezultat Brut (Profit/Pierdere)", "Suma (RON)": profit_brut},
                {"Indicator D100": "Bază impozabilă calculată", "Suma (RON)": round(baza, 2)},
                {"Indicator D100": f"Impozit datorat ({cont_imp_dat})", "Suma (RON)": impozit},
            ]))

            if impozit > 0 and st.button(f"Contabilizează Impozitul D100 ({cont_imp_ch} = {cont_imp_dat})", type="primary"):
                ok, msg = salveaza_nota_contabila(d_end, "D100", f"D100-{d_end.strftime('%Y-%m')}", f"Impozit {regim}", [(cont_imp_ch, cont_imp_dat, impozit)], modul="Declarații")
                st.success(msg)

        elif decl_aleasa.startswith("D112"):
            salarii_brute = df_per[df_per["cont_debitor"] == "641"]["suma"].sum()
            cas = df_per[df_per["cont_creditor"] == "4315"]["suma"].sum()
            cass = df_per[df_per["cont_creditor"] == "4316"]["suma"].sum()
            imp_sal = df_per[df_per["cont_creditor"] == "444"]["suma"].sum()
            cam = df_per[df_per["cont_creditor"] == "436"]["suma"].sum()

            st.table(pd.DataFrame([
                {"Obligație D112": "Fond salarii brute (641)", "Suma (RON)": round(salarii_brute, 2)},
                {"Obligație D112": "CAS 25% (4315)", "Suma (RON)": round(cas, 2)},
                {"Obligație D112": "CASS 10% (4316)", "Suma (RON)": round(cass, 2)},
                {"Obligație D112": "Impozit pe venituri din salarii 10% (444)", "Suma (RON)": round(imp_sal, 2)},
                {"Obligație D112": "CAM 2.25% (436)", "Suma (RON)": round(cam, 2)},
                {"Obligație D112": "TOTAL OBLIGAȚII D112 DE PLATĂ", "Suma (RON)": round(cas + cass + imp_sal + cam, 2)},
            ]))

            with st.expander("Calculator & Înregistrare Stat de Salarii"):
                brut_nou = st.number_input("Salariu Brut Total (RON)", min_value=0.0, value=5000.0, step=100.0)
                if brut_nou > 0 and st.button("Contabilizează Stat Salarii", type="primary"):
                    v_cas = round(brut_nou * 0.25, 2)
                    v_cass = round(brut_nou * 0.10, 2)
                    v_imp = round((brut_nou - v_cas - v_cass) * 0.10, 2)
                    v_cam = round(brut_nou * 0.0225, 2)
                    linii_sal = [
                        ("641", "421", brut_nou),
                        ("421", "4315", v_cas),
                        ("421", "4316", v_cass),
                        ("421", "444", v_imp),
                        ("646", "436", v_cam),
                    ]
                    ok, msg = salveaza_nota_contabila(d_end, "Stat Salarii", f"SAL-{d_end.strftime('%Y-%m')}", "Înregistrare stat salarii", linii_sal, modul="Declarații")
                    st.success(msg)
                    st.rerun()

# ==========================================
# MODUL 9: PLAN DE CONTURI
# ==========================================
elif meniu == "Plan de Conturi":
    randeaza_header("Planul de Conturi General", "Structura completă pe clase (1–9) conform OMFP 1802/2014 și administrare conturi analitice", "Clasele 1–9")

    with st.container(border=True):
        clasa_filtru = st.selectbox("Filtrează după Clasă:", [
            "Toate clasele",
            "Clasa 1 - Capitaluri, provizioane, împrumuturi",
            "Clasa 2 - Imobilizări",
            "Clasa 3 - Stocuri și producție în curs",
            "Clasa 4 - Terți",
            "Clasa 5 - Trezorerie",
            "Clasa 6 - Cheltuieli",
            "Clasa 7 - Venituri",
            "Clasa 8 - Conturi speciale",
            "Clasa 9 - Contabilitate de gestiune"
        ])

        df_afis = df_conturi.copy()
        if clasa_filtru != "Toate clasele":
            cifra_clasa = clasa_filtru.split(" ")[1]
            df_afis = df_afis[df_afis["simbol"].str.startswith(cifra_clasa)]

        st.dataframe(df_afis, use_container_width=True, hide_index=True)

    with st.expander("Adaugă un cont analitic sau sintetic nou"):
        c1, c2, c3, c4 = st.columns(4)
        nou_simbol = c1.text_input("Simbol cont (ex: 628.01)")
        noua_den = c2.text_input("Denumire cont")
        nou_tip = c3.selectbox("Tip cont", ["A", "P", "B"])
        noua_cat = c4.selectbox("Categorie", ["Financiar", "Gestiune"])
        if st.button("Adaugă Cont", type="primary"):
            try:
                cur = conn.cursor()
                cur.execute("INSERT INTO conturi (simbol, denumire, tip, categorie) VALUES (?, ?, ?, ?)", (nou_simbol, noua_den, nou_tip, noua_cat))
                conn.commit()
                log_actiune("Plan Conturi", "Adăugare Cont", f"{nou_simbol} - {noua_den}")
                st.success(f"Contul {nou_simbol} a fost adăugat!")
                st.rerun()
            except Exception as e:
                st.error(f"Eroare: {e}")

# ==========================================
# MODUL 10: JURNAL & AUDIT
# ==========================================
elif meniu == "Jurnal & Audit":
    randeaza_header("Registru Jurnal & Trasabilitate Audit", "Evidența cronologică a tuturor înregistrărilor contabile și jurnalul de audit al operațiunilor", "Control Intern")

    tab1, tab2 = st.tabs(["Registrul Jurnal Contabil", "Jurnal Audit Acțiuni Aplicație"])

    with tab1:
        with st.container(border=True):
            df_jurnal = pd.read_sql("""
                SELECT 
                    nc.id AS ID_Nota,
                    nc.data AS Data,
                    nc.tip_document AS Tip_Doc,
                    nc.numar_document AS Nr_Doc,
                    COALESCE(p.denumire, '-') AS Partener,
                    nc.explicatie AS Explicatie,
                    i.cont_debitor AS Cont_Debitor,
                    i.cont_creditor AS Cont_Creditor,
                    i.suma AS Suma_RON
                FROM inregistrari i
                JOIN note_contabile nc ON i.nota_id = nc.id
                LEFT JOIN parteneri p ON nc.partener_id = p.id
                ORDER BY nc.data DESC, nc.id DESC, i.id ASC
            """, conn)
            st.dataframe(df_jurnal, use_container_width=True, hide_index=True)

            if not df_jurnal.empty:
                csv_data = df_jurnal.to_csv(index=False).encode("utf-8-sig")
                st.download_button("Exportă Registrul Jurnal (CSV / Excel)", data=csv_data, file_name="registru_jurnal.csv", mime="text/csv")

    with tab2:
        with st.container(border=True):
            df_audit = pd.read_sql("SELECT id AS ID, timestamp AS Data_Ora, modul AS Modul, actiune AS Actiune, detalii AS Detalii FROM audit_log ORDER BY id DESC", conn)
            st.dataframe(df_audit, use_container_width=True, hide_index=True)

conn.close()