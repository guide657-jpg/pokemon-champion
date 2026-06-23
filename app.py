import streamlit as st
import requests
import math
import plotly.graph_objects as go

# ======================
# CONFIG
# ======================
st.set_page_config(
    page_title="PokéAnalytica Champion",
    page_icon="⚡",
    layout="wide"
)

# Initialize Session State สำหรับเก็บสมาชิกในทีม 6 ตัว
if "pokemon_team" not in st.session_state:
    st.session_state.pokemon_team = []

# ======================
# CSS (UI Refinement)
# ======================
st.markdown("""
<style>
.stApp {
    background: 
        radial-gradient(circle at top right, rgba(37, 99, 235, 0.15), transparent 45%),
        radial-gradient(circle at bottom left, rgba(245, 158, 11, 0.05), transparent 40%),
        linear-gradient(180deg, #020617, #0f172a);
    color: #f8fafc;
    font-family: 'Inter', sans-serif;
}

.brand {
    font-size: 42px;
    font-weight: 900;
    background: linear-gradient(90deg, #38bdf8, #facc15);
    -webkit-background-clip: text;
    color: transparent;
    letter-spacing: -1px;
}

.subtitle {
    color: #94a3b8;
    font-size: 16px;
    margin-bottom: 30px;
}

.card {
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(51, 65, 85, 0.5);
    border-radius: 20px;
    padding: 25px;
    margin-bottom: 20px;
    backdrop-filter: blur(12px);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
}

.title {
    font-size: 20px;
    font-weight: 800;
    color: #38bdf8;
    margin-bottom: 15px;
}

div[data-testid="stMetricValue"] {
    font-size: 28px !important;
    font-weight: 800 !important;
    color: #facc15 !important;
}
div[data-testid="stMetric"] {
    background: rgba(30, 41, 59, 0.5);
    padding: 8px 12px;
    border-radius: 12px;
}

/* ปุ่มสไตล์ Pro Premium */
.stButton>button {
    background: linear-gradient(90deg, #38bdf8 0%, #2563eb 100%) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 10px !important;
    transition: all 0.2s ease;
}
.stButton>button:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(37, 99, 235, 0.4);
}
</style>
""", unsafe_allow_html=True)

# ======================
# HEADER
# ======================
st.markdown('<div class="brand">⚡ PokéAnalytica PRO</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Ultimate Pokémon Competitive Battle Analyzer & EV Optimizer</div>', unsafe_allow_html=True)

# ======================
# FUNCTIONS
# ======================
def calc_stat(base, ev, nature=1):
    return math.floor((math.floor(((2 * base + 31 + math.floor(ev / 4)) * 50) / 100) + 5) * nature)

def calc_hp(base, ev):
    if base == 1: return 1
    return math.floor(((2 * base + 31 + math.floor(ev / 4)) * 50) / 100) + 50 + 10

# ======================
# SEARCH INPUT
# ======================
pokemon = st.text_input("🔎 Search Pokémon", "garchomp").lower().strip()

if pokemon:
    data = requests.get(f"https://pokeapi.co/api/v2/pokemon/{pokemon}")
    
    if data.status_code == 200:
        p = data.json()
        stats = {x["stat"]["name"]: x["base_stat"] for x in p["stats"]}
        img = p["sprites"]["other"]["official-artwork"]["front_default"]
        types = [t["type"]["name"].upper() for t in p["types"]]
        
        left, right = st.columns([1, 1], gap="large")
        
        # ==========================================
        # LEFT COLUMN: CONFIG & SLIDERS
        # ==========================================
        with left:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f'<div class="title">🐉 {p["name"].upper()} PROFILER</div>', unsafe_allow_html=True)
            
            img_col, info_col = st.columns([4, 5])
            with img_col:
                if img: st.image(img, use_container_width=True)
            
            with info_col:
                st.markdown(f"**⚡ Type:** `{' | '.join(types)}`")
                nature = st.selectbox(
                    "Select Combat Nature",
                    ["Jolly (+Speed, -Sp.Atk)", "Adamant (+Atk, -Sp.Atk)", "Timid (+Speed, -Atk)", "Modest (+Sp.Atk, -Atk)"]
                )
                
                # ปุ่มกดเพิ่มเข้าทีม (จำกัดสิทธิ์ทีมละ 6 ตัว)
                if st.button("➕ Add to Team Squad (Max 6)"):
                    if len(st.session_state.pokemon_team) < 6:
                        st.session_state.pokemon_team.append({
                            "name": p["name"].upper(),
                            "image": img,
                            "type": " | ".join(types)
                        })
                        st.toast(f"เพิ่ม {p['name'].upper()} เข้าทีมสำเร็จ!", icon="✅")
                    else:
                        st.error("❌ ทีมของคุณเต็มแล้ว! ล้างข้อมูลทีมด้านล่างก่อนเพิ่มตัวใหม่")
            
            st.write("---")
            st.markdown('<div class="title">🎯 EV Effort Allocator</div>', unsafe_allow_html=True)
            
            ev_hp = st.slider("EV - HP", 0, 252, 0, step=4)
            ev_atk = st.slider("EV - Attack", 0, 252, 252, step=4)
            ev_spd = st.slider("EV - Speed", 0, 252, 252, step=4)
            
            spd_nature = 1.1 if "Jolly" in nature or "Timid" in nature else 1.0
            
            hp_val = calc_hp(stats["hp"], ev_hp)
            atk_val = calc_stat(stats["attack"], ev_atk)
            spd_val = calc_stat(stats["speed"], ev_spd, spd_nature)
            
            st.write("---")
            c1, c2, c3 = st.columns(3)
            c1.metric("❤️ HP", hp_val)
            c2.metric("⚔️ ATK", atk_val)
            c3.metric("⚡ SPD", spd_val)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
        # ==========================================
        # RIGHT COLUMN: PLOTLY RADAR & SPEED TIER
        # ==========================================
        with right:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="title">📊 Base Stat Radar Matrix</div>', unsafe_allow_html=True)
            
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=[stats["hp"], stats["attack"], stats["defense"], stats["special-attack"], stats["special-defense"], stats["speed"]],
                theta=["HP", "ATK", "DEF", "SPA", "SPD", "SPE"],
                fill="toself",
                fillcolor="rgba(56, 189, 248, 0.2)",
                line=dict(color="#38bdf8", width=2.5)
            ))
            
            # แก้ไขจุดนี้: เปลี่ยนจาก 'transparent' เป็น 'rgba(0,0,0,0)' หายระเบิด 100%
            fig.update_layout(
                polar=dict(
                    bgcolor="rgba(15, 23, 42, 0.8)",
                    radialaxis=dict(visible=True, gridcolor="#334155", linecolor="rgba(0,0,0,0)", tickfont=dict(color="#64748b")),
                    angularaxis=dict(gridcolor="#334155", tickfont=dict(color="#94a3b8", size=12, weight="bold"))
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="white",
                margin=dict(t=20, b=20, l=40, r=40),
                height=320
            )
            
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Speed Tier Card
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="title">⚡ Speed Tier Analysis (Lv.50 Meta)</div>', unsafe_allow_html=True)
            st.write(f"ความเร็วปัจจุบันของคุณ: <span style='color:#facc15; font-weight:800;'>{spd_val}</span>", unsafe_allow_html=True)
            st.write(" ")
            
            meta_benchmarks = {"Zacian (Max)": 220, "Dragapult (Max)": 213, "Urshifu (Max)": 164, "Incineroar (Base)": 80}
            
            for name, value in meta_benchmarks.items():
                if spd_val >= value:
                    st.markdown(f"<div style='background:rgba(34,197,94,0.12); padding:10px 15px; border-radius:10px; border-left:4px solid #22c55e; margin-bottom:10px; color:#4ade80;'>🟢 <b>Outspeed</b> {name} <span style='float:right; opacity:0.8;'>({value} SPD)</span></div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div style='background:rgba(239,68,68,0.12); padding:10px 15px; border-radius:10px; border-left:4px solid #ef4444; margin-bottom:10px; color:#f87171;'>🔴 <b>Slower than</b> {name} <span style='float:right; opacity:0.8;'>({value} SPD)</span></div>", unsafe_allow_html=True)
                    
            st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.error("❌ ไม่พบข้อมูล Pokémon")

# ==========================================
# BOTTOM REGION: REAL-TIME TEAM GRID (6 SLOTS)
# ==========================================
st.write("---")
st.markdown('<div class="brand" style="font-size:32px;">🛡️ Your Active Battle Squad</div>', unsafe_allow_html=True)

if not st.session_state.pokemon_team:
    st.info("ทีมของคุณยังว่างอยู่ ลองค้นหาโปเกมอนด้านบนแล้วกดปุ่มเพิ่มเข้าทีมได้เลยครับ! 👆")
else:
    if st.button("🗑️ Clear Entire Squad"):
        st.session_state.pokemon_team = []
        st.rerun()
        
    # จัดเรียงบล็อกโปเกมอนแบ่งเป็นแถวละ 3 ตัวตามคอนเซปต์ภาพของคุณ
    team_cols = st.columns(3)
    for idx, member in enumerate(st.session_state.pokemon_team):
        with team_cols[idx % 3]:
            st.markdown('<div class="card" style="text-align:center; background: rgba(30, 41, 59, 0.4);">', unsafe_allow_html=True)
            st.markdown(f"<div style='color:#38bdf8; font-weight:800; font-size:18px; margin-bottom:10px;'>Slot {idx+1}: {member['name']}</div>", unsafe_allow_html=True)
            if member['image']:
                st.image(member['image'], width=120)
            st.caption(f"Element: {member['type']}")
            st.text_input("Hold Item Add-on", placeholder="เช่น Choice Specs...", key=f"item_{idx}")
            st.markdown('</div>', unsafe_allow_html=True)