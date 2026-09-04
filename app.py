import streamlit as st
import pymongo
import bcrypt
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
import plotly.express as px
import pandas as pd
from bson import ObjectId

load_dotenv()

try:
    MONGO_URI = st.secrets["MONGO_URI"]
except (KeyError, FileNotFoundError):
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27018/gym_management")

# ─── Images Unsplash ─────────────────────────────────────────────────────────
IMG_HERO = "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=1400&h=600&fit=crop"
IMG_MUSCU = "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=600&h=400&fit=crop"
IMG_CARDIO = "https://images.unsplash.com/photo-1576678927484-cc907957088c?w=600&h=400&fit=crop"
IMG_CROSSFIT = "https://images.unsplash.com/photo-1541534741688-6078c6bfb5c5?w=600&h=400&fit=crop"
IMG_YOGA = "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=600&h=400&fit=crop"
IMG_BOXE = "https://images.unsplash.com/photo-1549719386-74dfcbf7dbed?w=600&h=400&fit=crop"
IMG_SPINNING = "https://images.unsplash.com/photo-1534787238916-9ba6764efd4f?w=600&h=400&fit=crop"
IMG_COACH_H = "https://images.unsplash.com/photo-1567013127542-490d757e51fc?w=400&h=400&fit=crop&crop=face"
IMG_COACH_F = "https://images.unsplash.com/photo-1594381898411-846e7d193883?w=400&h=400&fit=crop&crop=face"

SERVICES = [
    {"titre": "Musculation", "desc": "Salle complete avec equipements professionnels : halteres, barres, machines pour tous les groupes musculaires.", "image": IMG_MUSCU, "horaire": "6h00 - 22h00", "icon": "muscu"},
    {"titre": "Cardio", "desc": "Zone cardio moderne avec tapis de course, velos elliptiques, rameurs et velos d'appartement.", "image": IMG_CARDIO, "horaire": "6h00 - 22h00", "icon": "cardio"},
    {"titre": "CrossFit", "desc": "Entrainement CrossFit intensif avec coach certifie. WOD du jour, travail fonctionnel.", "image": IMG_CROSSFIT, "horaire": "7h00 - 20h00", "icon": "crossfit"},
    {"titre": "Yoga & Stretching", "desc": "Cours de yoga et stretching pour ameliorer votre souplesse et reduire le stress.", "image": IMG_YOGA, "horaire": "8h00 - 19h00", "icon": "yoga"},
    {"titre": "Boxe & MMA", "desc": "Cours de boxe anglaise, francaise et MMA. Sac de frappe, padwork et sparring.", "image": IMG_BOXE, "horaire": "16h00 - 21h00", "icon": "boxe"},
    {"titre": "Spinning", "desc": "Cours de velo en groupe avec musique motivante. Brulez jusqu'a 500 calories.", "image": IMG_SPINNING, "horaire": "7h00 - 20h00", "icon": "spinning"},
]

# ─── Database ────────────────────────────────────────────────────────────────
@st.cache_resource
def get_db():
    client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=8000)
    return client["gym_management"]

def db_ok():
    try:
        db.command("ping")
        return True
    except Exception:
        return False

db = None

try:
    db = get_db()
    if not db_ok():
        raise ConnectionError("Impossible de se connecter a MongoDB.")
except Exception as e:
    st.error(f"Erreur de connexion a la base de donnees : {e}")
    st.warning("Veuillez verifier votre URI MongoDB (secret MONGO_URI) dans les parametres de Streamlit Cloud.")
    st.stop()

# ─── Helpers ─────────────────────────────────────────────────────────────────
def hash_password(pw):
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()

def check_password(pw, hashed):
    return bcrypt.checkpw(pw.encode(), hashed.encode())

def find_user_by_email(email):
    try:
        return db.users.find_one({"email": email})
    except Exception:
        return None

def get_user(uid):
    try:
        return db.users.find_one({"_id": ObjectId(uid)})
    except Exception:
        return None

def get_membre_by_user(uid):
    try:
        return db.membres.find_one({"userId": ObjectId(uid)})
    except Exception:
        return None

def get_membre(mid):
    try:
        return db.membres.find_one({"_id": ObjectId(mid)})
    except Exception:
        return None

def get_all(collection, query=None):
    try:
        return list(db[collection].find(query or {}))
    except Exception:
        return []

# ─── Session State ──────────────────────────────────────────────────────────
if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "accueil_publique"

def logout():
    st.session_state.user = None
    st.session_state.page = "accueil_publique"
    st.rerun()

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(page_title="GymPro - Salle de Sport", page_icon="🏋️", layout="wide")

# ─── CSS ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

* { font-family: 'Inter', sans-serif !important; }

.hero-section {
    background: linear-gradient(135deg, rgba(15,23,42,0.85), rgba(30,58,95,0.85)),
                url('""" + IMG_HERO + """');
    background-size: cover; background-position: center;
    padding: 80px 40px; text-align: center; color: white; border-radius: 16px;
    margin-bottom: 2rem;
}
.hero-section h1 { font-size: 3rem; font-weight: 900; margin-bottom: 16px; }
.hero-section p { font-size: 1.15rem; color: #cbd5e1; max-width: 650px; margin: 0 auto 28px; }

.main-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 1.5rem 2rem; border-radius: 12px; color: white; margin-bottom: 1.5rem;
}

.service-card {
    background: white; border-radius: 16px; overflow: hidden;
    box-shadow: 0 4px 20px rgba(0,0,0,0.08); transition: transform 0.3s, box-shadow 0.3s;
    margin-bottom: 1.5rem;
}
.service-card:hover { transform: translateY(-6px); box-shadow: 0 12px 40px rgba(0,0,0,0.15); }
.service-card img { width: 100%; height: 220px; object-fit: cover; }
.service-card-body { padding: 24px; }
.service-card-body h3 { font-weight: 700; margin: 0 0 8px; font-size: 1.15rem; }
.service-card-body p { color: #64748b; font-size: 0.9rem; line-height: 1.5; margin: 0 0 12px; }
.service-badge { background: #dbeafe; color: #1d4ed8; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 700; }

.prix-card {
    background: white; border-radius: 16px; padding: 32px; text-align: center;
    box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 3px solid transparent;
}
.prix-card.populaire { border-color: #10b981; position: relative; }
.prix-pop { position: absolute; top: -14px; right: 16px; background: #10b981; color: white; padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 700; }

.coach-card {
    background: white; border-radius: 16px; overflow: hidden;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06); text-align: center;
}
.coach-card img { width: 100%; height: 200px; object-fit: cover; }
.coach-card-body { padding: 20px; }
.coach-card-body h4 { font-weight: 700; margin: 0 0 4px; }
.coach-card-body .spec { color: #3b82f6; font-weight: 600; font-size: 0.9rem; margin-bottom: 8px; }
.coach-card-body .stars { color: #f59e0b; font-size: 0.9rem; margin-bottom: 8px; }

.footer {
    background: #0f172a; color: #94a3b8; padding: 40px; text-align: center;
    border-radius: 12px; margin-top: 2rem;
}
.footer a { color: #60a5fa; text-decoration: none; }
.footer-brand { font-size: 1.3rem; color: #60a5fa; font-weight: 700; margin-bottom: 8px; }

.nav-btn { border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; font-weight: 600; font-size: 0.9rem; }

div[data-testid="stMetric"] {
    background: white; padding: 1rem; border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] { padding: 10px 20px; border-radius: 8px 8px 0 0; }

.stat-number { font-size: 2.5rem; font-weight: 800; color: #667eea; margin: 0; }
.stat-label { color: #64748b; font-size: 0.9rem; margin: 0; }
</style>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
#  PAGE D'ACCUEIL PUBLIQUE (sans connexion)
# ═════════════════════════════════════════════════════════════════════════════
def page_accueil_publique():
    st.markdown("""
    <div class="hero-section">
        <h1>GymPro</h1>
        <p>Transformez votre corps, depassez vos limites. Equipements de qualite professionnelle, coaches certifies.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("S'abonner - a partir de 5 000 AR", use_container_width=True, type="primary"):
            st.session_state.page = "login"
            st.rerun()
    with col2:
        if st.button("Voir nos Coachs", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

    st.markdown("---")

    # ── Services ──
    st.markdown("<h2 style='text-align:center; font-weight:800; margin-bottom:8px;'>Nos Services</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#64748b; margin-bottom:2rem;'>Decouvrez nos installations et programmes d'entrainement</p>", unsafe_allow_html=True)

    for i in range(0, len(SERVICES), 3):
        cols = st.columns(3)
        for j, col in enumerate(cols):
            idx = i + j
            if idx < len(SERVICES):
                s = SERVICES[idx]
                with col:
                    st.markdown(f"""
                    <div class="service-card">
                        <img src="{s['image']}" alt="{s['titre']}" onerror="this.style.display='none'">
                        <div class="service-card-body">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                                <h3>{s['titre']}</h3>
                                <span class="service-badge">5 000 AR</span>
                            </div>
                            <p>{s['desc']}</p>
                            <div style="color:#10b981; font-size:0.85rem; font-weight:500;">&#128336; {s['horaire']}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Tarifs ──
    st.markdown("<h2 style='text-align:center; font-weight:800; margin-bottom:8px;'>Nos Tarifs</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#64748b; margin-bottom:2rem;'>Choisissez l'abonnement qui vous convient</p>", unsafe_allow_html=True)

    tc1, tc2, tc3 = st.columns(3)
    with tc1:
        st.markdown("""
        <div class="prix-card">
            <div style="font-size:1.2rem; font-weight:700; margin-bottom:8px;">Mensuel</div>
            <div style="font-size:2.5rem; font-weight:800; color:#3b82f6;">5 000 <span style="font-size:1rem; color:#64748b;">AR</span></div>
            <div style="color:#64748b; font-size:0.9rem; margin-top:8px;">Acces complet a toutes les salles</div>
            <div style="color:#64748b; font-size:0.85rem; margin-top:4px;">1 mois</div>
        </div>
        """, unsafe_allow_html=True)
    with tc2:
        st.markdown("""
        <div class="prix-card populaire">
            <div class="prix-pop">-10%</div>
            <div style="font-size:1.2rem; font-weight:700; margin-bottom:8px;">Trimestriel</div>
            <div style="font-size:2.5rem; font-weight:800; color:#10b981;">13 500 <span style="font-size:1rem; color:#64748b;">AR</span></div>
            <div style="color:#64748b; font-size:0.9rem; margin-top:8px;">Economisez 10% sur 3 mois</div>
            <div style="color:#64748b; font-size:0.85rem; margin-top:4px;">3 mois</div>
        </div>
        """, unsafe_allow_html=True)
    with tc3:
        st.markdown("""
        <div class="prix-card">
            <div style="font-size:1.2rem; font-weight:700; margin-bottom:8px;">Annuel</div>
            <div style="font-size:2.5rem; font-weight:800; color:#8b5cf6;">48 000 <span style="font-size:1rem; color:#64748b;">AR</span></div>
            <div style="color:#64748b; font-size:0.9rem; margin-top:8px;">Economisez 20% sur 12 mois</div>
            <div style="color:#64748b; font-size:0.85rem; margin-top:4px;">12 mois</div>
        </div>
        """, unsafe_allow_html=True)

    if st.button("Choisir un abonnement", use_container_width=True, type="primary", key="btn_choisir_abo"):
        st.session_state.page = "login"
        st.rerun()

    st.markdown("---")

    # ── Coaches ──
    st.markdown("<h2 style='text-align:center; font-weight:800; margin-bottom:8px;'>Nos Coachs</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#64748b; margin-bottom:2rem;'>Des professionnels certifies a votre service</p>", unsafe_allow_html=True)

    coaches = get_all("coaches")
    if coaches:
        for i in range(0, min(len(coaches), 6), 3):
            cols = st.columns(3)
            for j, col in enumerate(cols):
                idx = i + j
                if idx < len(coaches):
                    c = coaches[idx]
                    u = get_user(str(c["userId"]))
                    if u:
                        photo = c.get("photo") or (IMG_COACH_F if "Marie" in u.get("prenom", "") or "Nomena" in u.get("prenom", "") else IMG_COACH_H)
                        note = c.get("note", 5)
                        stars_html = "&#9733;" * int(note) + "&#9734;" * (5 - int(note))
                        with col:
                            st.markdown(f"""
                            <div class="coach-card">
                                <img src="{photo}" alt="{u['prenom']} {u['nom']}" onerror="this.src='{IMG_COACH_H}'">
                                <div class="coach-card-body">
                                    <h4>{u['prenom']} {u['nom']}</h4>
                                    <div class="spec">{c.get('specialite', '')}</div>
                                    <div class="stars">{stars_html} <span style="color:#64748b;">{note}</span></div>
                                    <p style="color:#64748b; font-size:0.85rem;">{c.get('bio', '')[:100]}...</p>
                                    <div style="display:flex; justify-content:space-between; border-top:1px solid #f1f5f9; padding-top:12px; margin-top:8px;">
                                        <div><div style="font-size:0.7rem; color:#94a3b8;">Tarif</div><div style="font-weight:700;">{c.get('tarif', 0):,} AR</div></div>
                                        <div><div style="font-size:0.7rem; color:#94a3b8;">Clients</div><div style="font-weight:600;">{c.get('nombreClients', 0)}</div></div>
                                    </div>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
    else:
        st.info("Aucun coach disponible pour le moment.")

    st.markdown("---")

    # ── Statistiques ──
    st.markdown("<h2 style='text-align:center; font-weight:800; margin-bottom:2rem;'>GymPro en chiffres</h2>", unsafe_allow_html=True)
    sc1, sc2, sc3, sc4 = st.columns(4)
    with sc1:
        st.markdown(f"<p class='stat-number'>{db.membres.count_documents({})}</p><p class='stat-label'>Membres inscrits</p>", unsafe_allow_html=True)
    with sc2:
        st.markdown(f"<p class='stat-number'>{len(coaches)}</p><p class='stat-label'>Coachs certifies</p>", unsafe_allow_html=True)
    with sc3:
        st.markdown(f"<p class='stat-number'>{db.seances.count_documents({})}</p><p class='stat-label'>Seances/semaine</p>", unsafe_allow_html=True)
    with sc4:
        st.markdown(f"<p class='stat-number'>6</p><p class='stat-label'>Activites</p>", unsafe_allow_html=True)

    # ── Footer ──
    st.markdown("""
    <div class="footer">
        <div class="footer-brand">&#127947; GymPro</div>
        <p>Ouvert du Lundi au Samedi — 6h00 a 22h00</p>
        <p>123 Avenue de l'Independance, Antananarivo</p>
        <p>Tel: 034 000 000 | Email: contact@gympro.mg</p>
        <p style="margin-top:16px; font-size:0.8rem; color:#475569;">&copy; 2026 GymPro. Tous droits reserves.</p>
    </div>
    """, unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
#  LOGIN / REGISTER
# ═════════════════════════════════════════════════════════════════════════════
def page_login():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style="text-align:center; margin-bottom:1.5rem;">
            <img src="https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=800&h=300&fit=crop"
                 style="width:100%; height:200px; object-fit:cover; border-radius:12px; margin-bottom:16px;"
                 onerror="this.style.display='none'">
            <h1 style="font-weight:900;">&#127947; GymPro</h1>
            <p style="color:#64748b;">Connectez-vous pour acceder a votre espace</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Retour a l'accueil", use_container_width=True):
            st.session_state.page = "accueil_publique"
            st.rerun()

        tab_login, tab_register = st.tabs(["Connexion", "Inscription"])

        with tab_login:
            email = st.text_input("Email", key="login_email", placeholder="votre@email.com")
            password = st.text_input("Mot de passe", type="password", key="login_pw")
            if st.button("Se connecter", use_container_width=True, type="primary"):
                if not email or not password:
                    st.error("Veuillez remplir votre email et votre mot de passe")
                else:
                    user = find_user_by_email(email)
                    if user and check_password(password, user["password"]):
                        st.session_state.user = {
                            "id": str(user["_id"]),
                            "nom": user["nom"],
                            "prenom": user["prenom"],
                            "email": user["email"],
                            "role": user["role"],
                        }
                        if user["role"] in ("admin", "coach"):
                            st.session_state.page = "dashboard"
                        else:
                            st.session_state.page = "client_home"
                        st.rerun()
                    else:
                        st.error("Email ou mot de passe incorrect")

        with tab_register:
            reg_nom = st.text_input("Nom", key="reg_nom")
            reg_prenom = st.text_input("Prenom", key="reg_prenom")
            reg_email = st.text_input("Email", key="reg_email")
            reg_pw = st.text_input("Mot de passe", type="password", key="reg_pw")
            reg_tel = st.text_input("Telephone", key="reg_tel")
            if st.button("S'inscrire", use_container_width=True, type="primary"):
                if not reg_nom or not reg_prenom or not reg_email or not reg_pw:
                    st.error("Veuillez remplir tous les champs obligatoires")
                elif "@" not in reg_email or "." not in reg_email:
                    st.error("Adresse email invalide")
                elif find_user_by_email(reg_email):
                    st.error("Cet email est deja utilise")
                else:
                    try:
                        user_id = db.users.insert_one({
                            "nom": reg_nom, "prenom": reg_prenom,
                            "email": reg_email, "password": hash_password(reg_pw),
                            "role": "membre", "telephone": reg_tel,
                            "photo": None, "createdAt": datetime.now(), "updatedAt": datetime.now(),
                        }).inserted_id
                        db.membres.insert_one({
                            "userId": user_id, "dateNaissance": None, "sexe": None,
                            "adresse": "", "statut": "actif", "dateInscription": datetime.now(),
                        })
                        st.success("Compte cree ! Connectez-vous.")
                        st.balloons()
                    except Exception as e:
                        st.error(f"Erreur lors de l'inscription : {e}")


# ═════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ═════════════════════════════════════════════════════════════════════════════
def render_sidebar():
    user = st.session_state.user
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding:16px 0;">
            <div style="font-size:1.8rem;">&#127947;</div>
            <div style="font-size:1.3rem; font-weight:800; color:#667eea;">GymPro</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(f"**{user['prenom']} {user['nom']}**")
        st.caption(f"Role : {user['role'].capitalize()}")
        st.divider()

        if user["role"] in ("admin", "coach"):
            pages = {
                "Accueil": "accueil_publique",
                "Dashboard": "dashboard",
                "Membres": "membres",
                "Coaches": "coaches",
                "Abonnements": "abonnements",
                "Paiements": "paiements",
                "Seances": "seances",
                "Presences": "presences",
            }
        else:
            pages = {
                "Accueil": "accueil_publique",
                "Mon Espace": "client_home",
                "Mon Abonnement": "client_abonnement",
                "Mes Presences": "client_presences",
                "Mes Paiements": "client_paiements",
            }

        for label, key in pages.items():
            if st.button(label, use_container_width=True, type="secondary" if st.session_state.page != key else "primary"):
                st.session_state.page = key
                st.rerun()

        st.divider()
        if st.button("Deconnexion", use_container_width=True):
            logout()


# ═════════════════════════════════════════════════════════════════════════════
#  DASHBOARD ADMIN / COACH
# ═════════════════════════════════════════════════════════════════════════════
def page_dashboard():
    user = st.session_state.user
    st.markdown(f'<div class="main-header"><h1 style="margin:0;color:white;">Dashboard</h1><p style="margin:0;color:#ddd;">Bienvenue {user["prenom"]}</p></div>', unsafe_allow_html=True)

    total_membres = db.membres.count_documents({})
    membres_actifs = db.membres.count_documents({"statut": "actif"})
    total_coaches = db.coaches.count_documents({})
    total_abonnements = db.abonnements.count_documents({"statut": "actif"})
    total_seances = db.seances.count_documents({})
    paiements = get_all("paiements")
    total_revenu = sum(p.get("montant", 0) for p in paiements if p.get("statut") == "paye")

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Membres", total_membres, f"{membres_actifs} actifs")
    col2.metric("Coaches", total_coaches)
    col3.metric("Abonnements actifs", total_abonnements)
    col4.metric("Seances", total_seances)
    col5.metric("Revenu total", f"{total_revenu:,.0f} AR")

    st.divider()

    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Revenu mensuel")
        monthly_data = {}
        for p in paiements:
            if p.get("statut") == "paye" and p.get("datePaiement"):
                d = p["datePaiement"]
                if isinstance(d, str):
                    d = datetime.fromisoformat(d.replace("Z", "+00:00"))
                key = d.strftime("%Y-%m")
                monthly_data[key] = monthly_data.get(key, 0) + p.get("montant", 0)
        if monthly_data:
            df_rev = pd.DataFrame(list(monthly_data.items()), columns=["Mois", "Revenu"]).sort_values("Mois")
            fig = px.bar(df_rev, x="Mois", y="Revenu", color_discrete_sequence=["#667eea"])
            fig.update_layout(height=300, margin=dict(t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucun paiement enregistre")

    with col_right:
        st.subheader("Repartition des abonnements")
        abos = get_all("abonnements")
        abo_types = {}
        for a in abos:
            t = a.get("type", "inconnu")
            abo_types[t] = abo_types.get(t, 0) + 1
        if abo_types:
            df_abo = pd.DataFrame(list(abo_types.items()), columns=["Type", "Nombre"])
            fig = px.pie(df_abo, names="Type", values="Nombre", color_discrete_sequence=["#667eea", "#764ba2", "#f093fb"])
            fig.update_layout(height=300, margin=dict(t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucun abonnement")

    st.subheader("Presences - 7 derniers jours")
    presences = get_all("presences")
    today = datetime.now().date()
    days_data = {}
    for i in range(7):
        d = today - timedelta(days=i)
        days_data[d.strftime("%d/%m")] = 0
    for pr in presences:
        pr_date = pr.get("date")
        if isinstance(pr_date, str):
            pr_date = datetime.fromisoformat(pr_date.replace("Z", "+00:00"))
        if isinstance(pr_date, datetime):
            pr_d = pr_date.date()
            if (today - pr_d).days < 7:
                key = pr_d.strftime("%d/%m")
                days_data[key] = days_data.get(key, 0) + 1
    df_pres = pd.DataFrame(list(days_data.items()), columns=["Jour", "Presences"]).sort_values("Jour")
    fig = px.line(df_pres, x="Jour", y="Presences", color_discrete_sequence=["#764ba2"], markers=True)
    fig.update_layout(height=300, margin=dict(t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 5 membres les plus assidus")
    membre_counts = {}
    for pr in presences:
        mid = str(pr.get("membreId", ""))
        membre_counts[mid] = membre_counts.get(mid, 0) + 1
    top5 = sorted(membre_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    if top5:
        rows = []
        for mid, count in top5:
            m = get_membre(mid)
            if m:
                u = get_user(str(m["userId"]))
                if u:
                    rows.append({"Nom": f"{u['prenom']} {u['nom']}", "Presences": count})
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("Aucune presence enregistree")


# ═════════════════════════════════════════════════════════════════════════════
#  GESTION MEMBRES (Admin detaille)
# ═════════════════════════════════════════════════════════════════════════════
def page_membres():
    st.markdown('<div class="main-header"><h1 style="margin:0;color:white;">Gestion des Membres</h1><p style="margin:0;color:#ddd;">Vue complete de tous les membres de la salle</p></div>', unsafe_allow_html=True)

    tab_list, tab_detail, tab_add = st.tabs(["Tous les membres", "Fiche membre detaillee", "Ajouter un membre"])

    # ── Onglet 1 : Liste complete ──
    with tab_list:
        membres = get_all("membres")
        if not membres:
            st.info("Aucun membre enregistre")
        else:
            rows = []
            membre_data = []
            for m in membres:
                u = get_user(str(m["userId"]))
                if u:
                    mid = str(m["_id"])
                    # Abonnement actif
                    abo = db.abonnements.find_one({"membreId": m["_id"], "statut": "actif"})
                    abo_type = abo.get("type", "-") if abo else "-"
                    abo_fin = ""
                    if abo and abo.get("dateFin"):
                        fin = abo["dateFin"]
                        if isinstance(fin, datetime):
                            abo_fin = fin.strftime("%d/%m/%Y")
                        else:
                            abo_fin = str(fin)[:10]
                    # Nombre de presences
                    nb_presences = db.presences.count_documents({"membreId": m["_id"]})
                    # Total paiements
                    paiements = list(db.paiements.find({"membreId": m["_id"]}))
                    total_paiements = sum(p.get("montant", 0) for p in paiements if p.get("statut") == "paye")
                    # Derniere presence
                    derniere = db.presences.find_one({"membreId": m["_id"]}, sort=[("date", -1)])
                    derniere_date = ""
                    if derniere and derniere.get("date"):
                        dd = derniere["date"]
                        if isinstance(dd, datetime):
                            derniere_date = dd.strftime("%d/%m/%Y")
                        else:
                            derniere_date = str(dd)[:10]

                    statut_badge = "Actif" if m.get("statut") == "actif" else "Inactif"
                    inscr = m.get("dateInscription", "")
                    if isinstance(inscr, datetime):
                        inscr = inscr.strftime("%d/%m/%Y")

                    rows.append({
                        "Nom": f"{u['prenom']} {u['nom']}",
                        "Email": u["email"],
                        "Telephone": u.get("telephone", ""),
                        "Sexe": m.get("sexe", ""),
                        "Statut": statut_badge,
                        "Inscription": inscr,
                        "Abonnement": abo_type.capitalize(),
                        "Expire le": abo_fin,
                        "Presences": nb_presences,
                        "Derniere visite": derniere_date,
                        "Total paye": f"{total_paiements:,.0f} AR",
                    })
                    membre_data.append({"id": mid, "nom": f"{u['prenom']} {u['nom']}", "statut": m.get("statut", "")})

            # Resume
            st.subheader("Resume")
            rc1, rc2, rc3, rc4 = st.columns(4)
            rc1.metric("Total membres", len(rows))
            actifs = sum(1 for r in rows if r["Statut"] == "Actif")
            rc2.metric("Actifs", actifs)
            rc3.metric("Inactifs", len(rows) - actifs)
            abos_actifs = sum(1 for r in rows if r["Abonnement"] != "-")
            rc4.metric("Avec abonnement", abos_actifs)

            st.divider()

            # Tableau
            if rows:
                # Filtre
                filtre = st.radio("Filtrer par statut", ["Tous", "Actifs", "Inactifs"], horizontal=True)
                filtered = rows
                if filtre == "Actifs":
                    filtered = [r for r in rows if r["Statut"] == "Actif"]
                elif filtre == "Inactifs":
                    filtered = [r for r in rows if r["Statut"] == "Inactif"]

                st.dataframe(pd.DataFrame(filtered), use_container_width=True, hide_index=True, height=400)

                st.divider()
                # Modifier / Supprimer
                st.subheader("Actions sur un membre")
                if membre_data:
                    action_cols = st.columns([2, 1, 1])
                    with action_cols[0]:
                        sel_nom = st.selectbox("Choisir un membre", [r["nom"] for r in membre_data], key="action_membre")
                        sel = next(r for r in membre_data if r["nom"] == sel_nom)
                    with action_cols[1]:
                        new_statut = st.selectbox("Statut", ["actif", "inactif"], index=0 if sel["statut"] == "actif" else 1, key="new_statut")
                        if st.button("Mettre a jour le statut", type="primary"):
                            db.membres.update_one({"_id": ObjectId(sel["id"])}, {"$set": {"statut": new_statut}})
                            st.success("Statut mis a jour !")
                            st.rerun()
                    with action_cols[2]:
                        st.write("")
                        if st.button("Supprimer ce membre", type="secondary"):
                            m = get_membre(sel["id"])
                            if m:
                                db.membres.delete_one({"_id": ObjectId(sel["id"])})
                                db.users.delete_one({"_id": m["userId"]})
                                st.success("Membre supprime")
                                st.rerun()

    # ── Onglet 2 : Fiche detaillee d'un membre ──
    with tab_detail:
        membres = get_all("membres")
        if not membres:
            st.info("Aucun membre enregistre")
        else:
            options_noms = []
            for m in membres:
                u = get_user(str(m["userId"]))
                if u:
                    options_noms.append((f"{u['prenom']} {u['nom']}", str(m["_id"]), str(u["_id"])))

            sel = st.selectbox("Choisir un membre a inspecter", [o[0] for o in options_noms], key="detail_membre")
            sel_info = next(o for o in options_noms if o[0] == sel)
            membre_id = sel_info[1]
            user_id = sel_info[2]

            m = get_membre(membre_id)
            u = get_user(user_id)

            if m and u:
                # ── Profil ──
                st.subheader(f"Profil de {u['prenom']} {u['nom']}")
                pc1, pc2 = st.columns(2)
                with pc1:
                    inscr = m.get("dateInscription", "")
                    if isinstance(inscr, datetime):
                        inscr = inscr.strftime("%d/%m/%Y %H:%M")
                    st.markdown(f"""
                    | Champ | Valeur |
                    |-------|--------|
                    | **Nom** | {u['prenom']} {u['nom']} |
                    | **Email** | {u['email']} |
                    | **Telephone** | {u.get('telephone', '-')} |
                    | **Sexe** | {m.get('sexe', '-')} |
                    | **Adresse** | {m.get('adresse', '-')} |
                    | **Statut** | {m.get('statut', '-')} |
                    | **Inscription** | {inscr} |
                    """)
                with pc2:
                    nb_presences = db.presences.count_documents({"membreId": m["_id"]})
                    nb_abos = db.abonnements.count_documents({"membreId": m["_id"]})
                    paiements_m = list(db.paiements.find({"membreId": m["_id"]}))
                    total_p = sum(p.get("montant", 0) for p in paiements_m if p.get("statut") == "paye")
                    st.metric("Presences totales", nb_presences)
                    st.metric("Abonnements total", nb_abos)
                    st.metric("Total paye", f"{total_p:,.0f} AR")

                st.divider()

                # ── Abonnements ──
                st.subheader("Abonnements")
                abos = list(db.abonnements.find({"membreId": m["_id"]}).sort("createdAt", -1))
                if abos:
                    abo_rows = []
                    for a in abos:
                        debut = a.get("dateDebut", "")
                        fin = a.get("dateFin", "")
                        if isinstance(debut, datetime): debut = debut.strftime("%d/%m/%Y")
                        if isinstance(fin, datetime): fin = fin.strftime("%d/%m/%Y")
                        abo_rows.append({
                            "Type": a.get("type", ""),
                            "Debut": debut,
                            "Fin": fin,
                            "Prix": f"{a.get('prix', 0):,.0f} AR",
                            "Statut": a.get("statut", ""),
                        })
                    st.dataframe(pd.DataFrame(abo_rows), use_container_width=True, hide_index=True)
                else:
                    st.info("Aucun abonnement")

                # ── Paiements ──
                st.subheader("Paiements")
                if paiements_m:
                    p_rows = []
                    for p in paiements_m:
                        d = p.get("datePaiement", "")
                        if isinstance(d, datetime): d = d.strftime("%d/%m/%Y %H:%M")
                        p_rows.append({
                            "Montant": f"{p.get('montant', 0):,.0f} AR",
                            "Date": d,
                            "Mode": p.get("modePaiement", ""),
                            "Statut": p.get("statut", ""),
                        })
                    st.dataframe(pd.DataFrame(p_rows), use_container_width=True, hide_index=True)
                else:
                    st.info("Aucun paiement")

                # ── Presences ──
                st.subheader("Historique des presences")
                presences = list(db.presences.find({"membreId": m["_id"]}).sort("date", -1))
                if presences:
                    pr_rows = []
                    for p in presences:
                        d = p.get("date", "")
                        if isinstance(d, datetime): d = d.strftime("%d/%m/%Y")
                        pr_rows.append({
                            "Date": d,
                            "Arrivee": p.get("heureArrivee", ""),
                            "Depart": p.get("heureDepart", ""),
                        })
                    st.dataframe(pd.DataFrame(pr_rows), use_container_width=True, hide_index=True, height=300)

                    # Graphique presences par jour de la semaine
                    st.subheader("Presences par jour de la semaine")
                    jour_counts = {}
                    for p in presences:
                        d = p.get("date")
                        if isinstance(d, datetime):
                            j = d.strftime("%A")
                            jour_counts[j] = jour_counts.get(j, 0) + 1
                    if jour_counts:
                        jours_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                        jours_fr = {"Monday": "Lundi", "Tuesday": "Mardi", "Wednesday": "Mercredi", "Thursday": "Jeudi", "Friday": "Vendredi", "Saturday": "Samedi", "Sunday": "Dimanche"}
                        data = []
                        for j in jours_order:
                            if j in jour_counts:
                                data.append({"Jour": jours_fr.get(j, j), "Presences": jour_counts[j]})
                        if data:
                            df_j = pd.DataFrame(data)
                            fig = px.bar(df_j, x="Jour", y="Presences", color_discrete_sequence=["#667eea"])
                            fig.update_layout(height=250, margin=dict(t=10, b=10))
                            st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Aucune presence enregistree")

    # ── Onglet 3 : Ajouter un membre ──
    with tab_add:
        with st.form("add_membre"):
            st.subheader("Nouveau membre")
            c1, c2 = st.columns(2)
            nom = c1.text_input("Nom *")
            prenom = c2.text_input("Prenom *")
            email = c1.text_input("Email *")
            tel = c2.text_input("Telephone")
            pw = c1.text_input("Mot de passe *", type="password")
            sexe = c2.selectbox("Sexe", ["M", "F"])
            adresse = st.text_input("Adresse")
            c3, c4 = st.columns(2)
            date_naiss = c3.date_input("Date de naissance")
            submitted = st.form_submit_button("Creer le membre", type="primary")
            if submitted:
                if not nom or not prenom or not email or not pw:
                    st.error("Champs obligatoires manquants")
                elif find_user_by_email(email):
                    st.error("Email deja utilise")
                else:
                    uid = db.users.insert_one({
                        "nom": nom, "prenom": prenom, "email": email,
                        "password": hash_password(pw), "role": "membre",
                        "telephone": tel, "photo": None,
                        "createdAt": datetime.now(), "updatedAt": datetime.now(),
                    }).inserted_id
                    db.membres.insert_one({
                        "userId": uid, "dateNaissance": datetime.combine(date_naiss, datetime.min.time()) if date_naiss else None,
                        "sexe": sexe, "adresse": adresse, "statut": "actif",
                        "dateInscription": datetime.now(),
                    })
                    st.success(f"Membre {prenom} {nom} cree !")
                    st.balloons()
                    st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
#  GESTION COACHES
# ═════════════════════════════════════════════════════════════════════════════
def page_coaches():
    st.markdown('<div class="main-header"><h1 style="margin:0;color:white;">Gestion des Coaches</h1></div>', unsafe_allow_html=True)

    coaches = get_all("coaches")

    if coaches:
        for c in coaches:
            u = get_user(str(c["userId"]))
            if u:
                photo = c.get("photo") or (IMG_COACH_F if "Marie" in u.get("prenom", "") or "Nomena" in u.get("prenom", "") else IMG_COACH_H)
                col_img, col_info = st.columns([1, 3])
                with col_img:
                    st.image(photo, width=150)
                with col_info:
                    st.markdown(f"**{u['prenom']} {u['nom']}**")
                    st.caption(f"{c.get('specialite', '')} | {c.get('experience', '')}")
                    st.write(f"Note: {c.get('note', 0)} | Tarif: {c.get('tarif', 0):,} AR | Clients: {c.get('nombreClients', 0)}")
                    if c.get("bio"):
                        st.caption(c["bio"])
                st.divider()

    with st.expander("Ajouter un coach"):
        with st.form("add_coach"):
            c1, c2 = st.columns(2)
            nom = c1.text_input("Nom *")
            prenom = c2.text_input("Prenom *")
            email = c1.text_input("Email *")
            pw = c2.text_input("Mot de passe *", type="password")
            spec = c1.text_input("Specialite *")
            exp = c2.text_input("Experience")
            tarif = c1.number_input("Tarif (AR)", min_value=0, value=0)
            bio = c2.text_area("Bio")
            submitted = st.form_submit_button("Creer le coach", type="primary")
            if submitted:
                if not nom or not prenom or not email or not pw or not spec:
                    st.error("Champs obligatoires manquants")
                elif find_user_by_email(email):
                    st.error("Email deja utilise")
                else:
                    uid = db.users.insert_one({
                        "nom": nom, "prenom": prenom, "email": email,
                        "password": hash_password(pw), "role": "coach",
                        "telephone": "", "photo": None,
                        "createdAt": datetime.now(), "updatedAt": datetime.now(),
                    }).inserted_id
                    db.coaches.insert_one({
                        "userId": uid, "specialite": spec, "bio": bio,
                        "experience": exp, "certificats": [], "tarif": tarif,
                        "photo": None, "disponible": True, "note": 5,
                        "nombreClients": 0, "createdAt": datetime.now(), "updatedAt": datetime.now(),
                    })
                    st.success(f"Coach {prenom} {nom} cree !")
                    st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
#  GESTION ABONNEMENTS
# ═════════════════════════════════════════════════════════════════════════════
def page_abonnements():
    st.markdown('<div class="main-header"><h1 style="margin:0;color:white;">Gestion des Abonnements</h1></div>', unsafe_allow_html=True)

    tab_list, tab_add = st.tabs(["Liste des abonnements", "Creer un abonnement"])

    with tab_list:
        abos = get_all("abonnements")
        rows = []
        for a in abos:
            m = get_membre(str(a["membreId"]))
            if m:
                u = get_user(str(m["userId"]))
                if u:
                    rows.append({
                        "Membre": f"{u['prenom']} {u['nom']}",
                        "Type": a.get("type", ""),
                        "Debut": a.get("dateDebut", ""),
                        "Fin": a.get("dateFin", ""),
                        "Prix": f"{a.get('prix', 0):,.0f} AR",
                        "Statut": a.get("statut", ""),
                    })
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.info("Aucun abonnement enregistre")

    with tab_add:
        with st.form("add_abo"):
            membres = get_all("membres")
            membre_options = []
            for m in membres:
                u = get_user(str(m["userId"]))
                if u:
                    membre_options.append((f"{u['prenom']} {u['nom']}", str(m["_id"])))

            if membre_options:
                selected = st.selectbox("Membre", [f"{o[0]}" for o in membre_options])
                membre_id = next(o[1] for o in membre_options if o[0] == selected)
                type_abo = st.selectbox("Type", ["mensuel", "trimestriel", "annuel"])
                prix_map = {"mensuel": 5000, "trimestriel": 13500, "annuel": 48000}
                prix = st.number_input("Prix (AR)", min_value=0, value=prix_map.get(type_abo, 0))
                date_debut = st.date_input("Date de debut")
                duree = {"mensuel": 30, "trimestriel": 90, "annuel": 365}
                date_fin = date_debut + timedelta(days=duree.get(type_abo, 30))
                submitted = st.form_submit_button("Creer l'abonnement", type="primary")
                if submitted:
                    db.abonnements.insert_one({
                        "membreId": ObjectId(membre_id), "type": type_abo,
                        "dateDebut": datetime.combine(date_debut, datetime.min.time()),
                        "dateFin": datetime.combine(date_fin, datetime.min.time()),
                        "prix": prix, "statut": "actif",
                        "createdAt": datetime.now(), "updatedAt": datetime.now(),
                    })
                    st.success("Abonnement cree !")
                    st.rerun()
            else:
                st.warning("Aucun membre disponible.")


# ═════════════════════════════════════════════════════════════════════════════
#  GESTION PAIEMENTS
# ═════════════════════════════════════════════════════════════════════════════
def page_paiements():
    st.markdown('<div class="main-header"><h1 style="margin:0;color:white;">Gestion des Paiements</h1></div>', unsafe_allow_html=True)

    tab_list, tab_add = st.tabs(["Liste des paiements", "Enregistrer un paiement"])

    with tab_list:
        paiements = get_all("paiements")
        rows = []
        for p in paiements:
            m = get_membre(str(p["membreId"]))
            if m:
                u = get_user(str(m["userId"]))
                if u:
                    rows.append({
                        "Membre": f"{u['prenom']} {u['nom']}",
                        "Montant": f"{p.get('montant', 0):,.0f} AR",
                        "Date": p.get("datePaiement", ""),
                        "Mode": p.get("modePaiement", ""),
                        "Statut": p.get("statut", ""),
                    })
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.info("Aucun paiement enregistre")

    with tab_add:
        with st.form("add_paiement"):
            membres = get_all("membres")
            membre_options = []
            for m in membres:
                u = get_user(str(m["userId"]))
                if u:
                    membre_options.append((f"{u['prenom']} {u['nom']}", str(m["_id"])))
            if membre_options:
                selected = st.selectbox("Membre", [f"{o[0]}" for o in membre_options])
                membre_id = next(o[1] for o in membre_options if o[0] == selected)
                montant = st.number_input("Montant (AR)", min_value=0, value=0)
                mode = st.selectbox("Mode de paiement", ["especes", "carte", "mobile"])
                statut = st.selectbox("Statut", ["paye", "en_attente"])
                submitted = st.form_submit_button("Enregistrer le paiement", type="primary")
                if submitted:
                    db.paiements.insert_one({
                        "membreId": ObjectId(membre_id), "abonnementId": None,
                        "montant": montant, "datePaiement": datetime.now(),
                        "modePaiement": mode, "statut": statut,
                    })
                    st.success("Paiement enregistre !")
                    st.rerun()
            else:
                st.warning("Aucun membre disponible.")


# ═════════════════════════════════════════════════════════════════════════════
#  GESTION SEANCES
# ═════════════════════════════════════════════════════════════════════════════
def page_seances():
    st.markdown('<div class="main-header"><h1 style="margin:0;color:white;">Gestion des Seances</h1></div>', unsafe_allow_html=True)

    tab_list, tab_add = st.tabs(["Liste des seances", "Creer une seance"])

    with tab_list:
        seances = get_all("seances")
        rows = []
        for s in seances:
            u = get_user(str(s["coachId"]))
            coach_name = f"{u['prenom']} {u['nom']}" if u else "N/A"
            rows.append({
                "Titre": s.get("titre", ""),
                "Type": s.get("type", ""),
                "Coach": coach_name,
                "Jours": ", ".join(s.get("jours", [])),
                "Heure": f"{s.get('heureDebut', '')} - {s.get('heureFin', '')}",
                "Capacite": s.get("capaciteMax", 20),
            })
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.info("Aucune seance enregistree")

    with tab_add:
        with st.form("add_seance"):
            coaches = get_all("coaches")
            coach_options = []
            for c in coaches:
                u = get_user(str(c["userId"]))
                if u:
                    coach_options.append((f"{u['prenom']} {u['nom']}", str(c["userId"])))
            if coach_options:
                selected = st.selectbox("Coach", [f"{o[0]}" for o in coach_options])
                coach_id = next(o[1] for o in coach_options if o[0] == selected)
                titre = st.text_input("Titre *")
                type_seance = st.selectbox("Type", ["musculation", "cardio", "yoga", "boxing", "spinning", "crossfit"])
                description = st.text_area("Description")
                jours = st.multiselect("Jours", ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"])
                c1, c2 = st.columns(2)
                heure_debut = c1.text_input("Heure debut (ex: 08:00)")
                heure_fin = c2.text_input("Heure fin (ex: 09:00)")
                capacite = st.number_input("Capacite max", min_value=1, value=20)
                submitted = st.form_submit_button("Creer la seance", type="primary")
                if submitted:
                    if not titre or not jours or not heure_debut or not heure_fin:
                        st.error("Champs obligatoires manquants")
                    else:
                        db.seances.insert_one({
                            "coachId": ObjectId(coach_id), "titre": titre, "type": type_seance,
                            "description": description, "capaciteMax": capacite,
                            "jours": jours, "heureDebut": heure_debut, "heureFin": heure_fin,
                        })
                        st.success("Seance creee !")
                        st.rerun()
            else:
                st.warning("Aucun coach disponible.")


# ═════════════════════════════════════════════════════════════════════════════
#  GESTION PRESENCES
# ═════════════════════════════════════════════════════════════════════════════
def page_presences():
    st.markdown('<div class="main-header"><h1 style="margin:0;color:white;">Gestion des Presences</h1></div>', unsafe_allow_html=True)

    tab_list, tab_checkin = st.tabs(["Liste des presences", "Enregistrer une presence"])

    with tab_list:
        presences = get_all("presences")
        rows = []
        for p in presences:
            m = get_membre(str(p["membreId"]))
            if m:
                u = get_user(str(m["userId"]))
                if u:
                    rows.append({
                        "Membre": f"{u['prenom']} {u['nom']}",
                        "Date": p.get("date", ""),
                        "Arrivee": p.get("heureArrivee", ""),
                        "Depart": p.get("heureDepart", ""),
                    })
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.info("Aucune presence enregistree")

    with tab_checkin:
        with st.form("add_presence"):
            membres = get_all("membres")
            membre_options = []
            for m in membres:
                u = get_user(str(m["userId"]))
                if u:
                    membre_options.append((f"{u['prenom']} {u['nom']}", str(m["_id"])))
            if membre_options:
                selected = st.selectbox("Membre", [f"{o[0]}" for o in membre_options])
                membre_id = next(o[1] for o in membre_options if o[0] == selected)
                date_pres = st.date_input("Date")
                heure_arr = st.text_input("Heure d'arrivee (ex: 08:15)")
                heure_dep = st.text_input("Heure de depart (ex: 10:30)")
                submitted = st.form_submit_button("Enregistrer", type="primary")
                if submitted:
                    db.presences.insert_one({
                        "membreId": ObjectId(membre_id),
                        "date": datetime.combine(date_pres, datetime.min.time()),
                        "heureArrivee": heure_arr, "heureDepart": heure_dep,
                    })
                    st.success("Presence enregistree !")
                    st.rerun()
            else:
                st.warning("Aucun membre disponible.")


# ═════════════════════════════════════════════════════════════════════════════
#  PORTAIL CLIENT
# ═════════════════════════════════════════════════════════════════════════════
def page_client_home():
    user = st.session_state.user
    membre = get_membre_by_user(user["id"])

    st.markdown(f"""
    <div class="hero-section">
        <h1>Bienvenue {user['prenom']} !</h1>
        <p>Votre espace personnel GymPro. Gerez votre abonnement, consultez vos presences et paiements.</p>
    </div>
    """, unsafe_allow_html=True)

    if membre:
        abos = list(db.abonnements.find({"membreId": membre["_id"], "statut": "actif"}))
        if abos:
            a = abos[0]
            fin = a.get("dateFin", "")
            if isinstance(fin, datetime):
                fin = fin.strftime("%d/%m/%Y")
            st.success(f"Abonnement actif : **{a.get('type', '').capitalize()}** — Expire le {fin}")

    st.subheader("Nos Services")
    for i in range(0, len(SERVICES), 3):
        cols = st.columns(3)
        for j, col in enumerate(cols):
            idx = i + j
            if idx < len(SERVICES):
                s = SERVICES[idx]
                with col:
                    st.markdown(f"""
                    <div class="service-card">
                        <img src="{s['image']}" alt="{s['titre']}" onerror="this.style.display='none'">
                        <div class="service-card-body">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                                <h3>{s['titre']}</h3>
                                <span class="service-badge">5 000 AR</span>
                            </div>
                            <p>{s['desc']}</p>
                            <div style="color:#10b981; font-size:0.85rem; font-weight:500;">&#128336; {s['horaire']}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

    st.subheader("Nos Coachs")
    coaches = get_all("coaches")
    if coaches:
        for i in range(0, min(len(coaches), 6), 3):
            cols = st.columns(3)
            for j, col in enumerate(cols):
                idx = i + j
                if idx < len(coaches):
                    c = coaches[idx]
                    u = get_user(str(c["userId"]))
                    if u:
                        photo = c.get("photo") or (IMG_COACH_F if "Marie" in u.get("prenom", "") or "Nomena" in u.get("prenom", "") else IMG_COACH_H)
                        with col:
                            st.image(photo, width=200)
                            st.markdown(f"**{u['prenom']} {u['nom']}**")
                            st.caption(f"{c.get('specialite', '')} | {c.get('experience', '')}")
                            st.write(f"Note: {c.get('note', 0)} | Tarif: {c.get('tarif', 0):,} AR")


def page_client_abonnement():
    user = st.session_state.user
    membre = get_membre_by_user(user["id"])
    if not membre:
        st.error("Profil membre non trouve")
        return

    st.markdown('<div class="main-header"><h1 style="margin:0;color:white;">Mon Abonnement</h1></div>', unsafe_allow_html=True)

    abos = list(db.abonnements.find({"membreId": membre["_id"]}).sort("createdAt", -1))
    if abos:
        for a in abos:
            statut_emoji = "Actif" if a.get("statut") == "actif" else "Expire"
            color = "#10b981" if a.get("statut") == "actif" else "#ef4444"
            st.markdown(f"""
            <div style="background:white; padding:20px; border-radius:12px; box-shadow:0 2px 8px rgba(0,0,0,0.06); margin-bottom:16px; border-left:4px solid {color};">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <h3 style="margin:0; font-weight:700; text-transform:capitalize;">{a.get('type', '')}</h3>
                        <p style="margin:4px 0; color:#64748b;">Du {str(a.get('dateDebut', ''))[:10]} au {str(a.get('dateFin', ''))[:10]}</p>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:1.5rem; font-weight:800; color:{color};">{a.get('prix', 0):,} AR</div>
                        <div style="color:{color}; font-weight:600;">{statut_emoji}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Aucun abonnement. Souscrivez-en un !")

    st.divider()
    st.subheader("Souscrire")
    with st.form("sabonner"):
        type_abo = st.selectbox("Type d'abonnement", ["mensuel", "trimestriel", "annuel"])
        prix_map = {"mensuel": 5000, "trimestriel": 13500, "annuel": 48000}
        duree_map = {"mensuel": 30, "trimestriel": 90, "annuel": 365}
        st.write(f"Prix : **{prix_map[type_abo]:,} AR**")
        mode = st.selectbox("Mode de paiement", ["especes", "carte", "mobile"])
        submitted = st.form_submit_button("Souscrire", type="primary")
        if submitted:
            debut = datetime.now()
            fin = debut + timedelta(days=duree_map[type_abo])
            db.abonnements.insert_one({
                "membreId": membre["_id"], "type": type_abo,
                "dateDebut": debut, "dateFin": fin,
                "prix": prix_map[type_abo], "statut": "actif",
                "createdAt": datetime.now(), "updatedAt": datetime.now(),
            })
            db.paiements.insert_one({
                "membreId": membre["_id"], "abonnementId": None,
                "montant": prix_map[type_abo], "datePaiement": datetime.now(),
                "modePaiement": mode, "statut": "paye",
            })
            st.success("Abonnement cree et paiement enregistre !")
            st.rerun()


def page_client_presences():
    user = st.session_state.user
    membre = get_membre_by_user(user["id"])
    if not membre:
        st.error("Profil membre non trouve")
        return

    st.markdown('<div class="main-header"><h1 style="margin:0;color:white;">Mes Presences</h1></div>', unsafe_allow_html=True)

    presences = list(db.presences.find({"membreId": membre["_id"]}).sort("date", -1))
    if presences:
        rows = []
        for p in presences:
            d = p.get("date", "")
            if isinstance(d, datetime):
                d = d.strftime("%d/%m/%Y")
            rows.append({"Date": d, "Arrivee": p.get("heureArrivee", ""), "Depart": p.get("heureDepart", "")})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        total = len(presences)
        st.metric("Total visites", total)
    else:
        st.info("Aucune presence enregistree")


def page_client_paiements():
    user = st.session_state.user
    membre = get_membre_by_user(user["id"])
    if not membre:
        st.error("Profil membre non trouve")
        return

    st.markdown('<div class="main-header"><h1 style="margin:0;color:white;">Mes Paiements</h1></div>', unsafe_allow_html=True)

    paiements = list(db.paiements.find({"membreId": membre["_id"]}).sort("datePaiement", -1))
    if paiements:
        rows = []
        total = 0
        for p in paiements:
            montant = p.get("montant", 0)
            total += montant
            d = p.get("datePaiement", "")
            if isinstance(d, datetime):
                d = d.strftime("%d/%m/%Y")
            rows.append({
                "Montant": f"{montant:,.0f} AR",
                "Date": d,
                "Mode": p.get("modePaiement", ""),
                "Statut": p.get("statut", ""),
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        st.metric("Total paye", f"{total:,.0f} AR")
    else:
        st.info("Aucun paiement enregistre")


# ═════════════════════════════════════════════════════════════════════════════
#  ROUTING
# ═════════════════════════════════════════════════════════════════════════════
if st.session_state.user is None:
    if st.session_state.page == "accueil_publique":
        page_accueil_publique()
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("Se connecter", use_container_width=True, type="primary", key="btn_login_bottom"):
                st.session_state.page = "login"
                st.rerun()
    else:
        page_login()
else:
    render_sidebar()
    page = st.session_state.page

    if page == "accueil_publique":
        page_accueil_publique()
    elif page == "dashboard":
        page_dashboard()
    elif page == "membres":
        page_membres()
    elif page == "coaches":
        page_coaches()
    elif page == "abonnements":
        page_abonnements()
    elif page == "paiements":
        page_paiements()
    elif page == "seances":
        page_seances()
    elif page == "presences":
        page_presences()
    elif page == "client_home":
        page_client_home()
    elif page == "client_abonnement":
        page_client_abonnement()
    elif page == "client_presences":
        page_client_presences()
    elif page == "client_paiements":
        page_client_paiements()
