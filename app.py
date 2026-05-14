import streamlit as st
import base64
import json

st.set_page_config(
    page_title="WishMagic ✨",
    page_icon="🎉",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── helpers ───────────────────────────────────────────────────────────────────

def encode_wish(data: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(data).encode()).decode()

def decode_wish(token: str) -> dict | None:
    try:
        return json.loads(base64.urlsafe_b64decode(token.encode()).decode())
    except Exception:
        return None

# ── global CSS ────────────────────────────────────────────────────────────────
# Inputs use a solid opaque dark background so text is always visible
# regardless of whether the user runs Streamlit in light or dark theme.

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Lato:wght@300;400;700&display=swap');

html, body, [class*="css"] { font-family: 'Lato', sans-serif; }

/* ── app shell ── */
.stApp { background: #0d0d1a; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem !important; max-width: 740px; }

/* ── labels ── */
.stTextInput  label,
.stTextArea   label,
.stSelectbox  label {
    color: #ccccee !important;
    font-size: .9rem !important;
    font-weight: 700 !important;
}

/* ── INPUT TEXT — solid dark bg, bright text, always readable ── */
.stTextInput  > div > div > input,
.stTextArea   > div > div > textarea {
    background-color: #1c1c38 !important;
    color: #f0f0ff !important;
    caret-color: #f9c74f !important;
    border: 1.5px solid #3a3a60 !important;
    border-radius: 10px !important;
    font-family: 'Lato', sans-serif !important;
    font-size: .98rem !important;
}
.stTextInput  > div > div > input::placeholder,
.stTextArea   > div > div > textarea::placeholder {
    color: #6666aa !important;
    opacity: 1 !important;
}
.stTextInput  > div > div > input:focus,
.stTextArea   > div > div > textarea:focus {
    border-color: #f9c74f !important;
    box-shadow: 0 0 0 3px rgba(249,199,79,.2) !important;
    outline: none !important;
}

/* ── selectbox ── */
.stSelectbox > div > div > div {
    background-color: #1c1c38 !important;
    color: #f0f0ff !important;
    border: 1.5px solid #3a3a60 !important;
    border-radius: 10px !important;
}
.stSelectbox svg { fill: #f9c74f !important; }

/* ── generate / nav buttons ── */
div[data-testid="stButton"] > button,
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #f9c74f 0%, #f3722c 100%) !important;
    color: #1a1a2e !important;
    font-family: 'Lato', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1.05rem !important;
    border: none !important;
    border-radius: 12px !important;
    padding: .75rem 1.5rem !important;
    letter-spacing: .04em;
    transition: transform .15s, box-shadow .15s;
}
div[data-testid="stButton"] > button:hover,
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(249,199,79,.35) !important;
}

/* ── suggestion chip buttons (override gradient only for chip rows) ── */
[data-testid="stHorizontalBlock"] div[data-testid="stButton"] > button {
    background: rgba(249,199,79,.12) !important;
    color: #f9c74f !important;
    border: 1px solid rgba(249,199,79,.4) !important;
    border-radius: 20px !important;
    padding: .35rem .9rem !important;
    font-size: .82rem !important;
    font-weight: 600 !important;
    width: auto !important;
}
[data-testid="stHorizontalBlock"] div[data-testid="stButton"] > button:hover {
    background: rgba(249,199,79,.28) !important;
    box-shadow: none !important;
}

/* ── custom elements ── */
.wish-header { text-align: center; padding: 2rem 1rem 1.5rem; }
.wish-header h1 {
    font-family: 'Playfair Display', serif;
    font-size: clamp(2rem, 6vw, 3.4rem);
    background: linear-gradient(135deg, #f9c74f, #f8961e, #f3722c, #e63946);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0; line-height: 1.2;
}
.wish-header p { color: #8888aa; font-size: 1.05rem; margin-top: .5rem; }

.suggestion-label {
    font-size: .8rem; color: #8888aa; margin: .5rem 0 .3rem;
    font-weight: 700; letter-spacing: .06em; text-transform: uppercase;
}
.success-banner {
    background: rgba(67,170,139,.15);
    border: 1px solid rgba(67,170,139,.45);
    border-radius: 12px;
    padding: .85rem 1.2rem;
    color: #43aa8b;
    font-weight: 700;
    font-size: 1rem;
    margin: 1rem 0 .6rem;
}
</style>
""", unsafe_allow_html=True)

# ── wish type metadata ─────────────────────────────────────────────────────────

WISH_TYPES = {
    "🎂 Birthday":    {"emoji": "🎂", "color": "#f9c74f", "anim": "birthday"},
    "💑 Anniversary": {"emoji": "💑", "color": "#e63946", "anim": "anniversary"},
    "🎓 Graduation":  {"emoji": "🎓", "color": "#4cc9f0", "anim": "graduation"},
    "🎊 New Year":    {"emoji": "🎊", "color": "#f8961e", "anim": "newyear"},
    "💼 Promotion":   {"emoji": "💼", "color": "#43aa8b", "anim": "promotion"},
    "🌸 Festival":    {"emoji": "🌸", "color": "#f72585", "anim": "festival"},
    "❤️ Just Love":   {"emoji": "❤️", "color": "#e63946", "anim": "love"},
    "🏥 Get Well":    {"emoji": "🏥", "color": "#90e0ef", "anim": "getwell"},
}

AUTO_WISHES: dict[str, list[str]] = {
    "🎂 Birthday": [
        "May your birthday be filled with laughter, love, and everything your heart desires. Wishing you a day as magical as you are! 🎂✨",
        "Another year older, another year wiser, and another year more amazing! Here's to you on your special day. Happy Birthday! 🎉🎈",
        "On your birthday I wish you all the joy the universe can give — health, happiness, and beautiful moments to treasure forever. 🌟",
    ],
    "💑 Anniversary": [
        "Two hearts, one beautiful journey. Wishing you both a lifetime filled with love, laughter, and cherished memories. Happy Anniversary! 💑❤️",
        "Every day with you is a gift. Congratulations on another year of your wonderful love story. May it grow sweeter with every passing year! 🌹",
        "Your love is an inspiration to everyone around you. Happy Anniversary — here's to many more beautiful chapters together! 💍✨",
    ],
    "🎓 Graduation": [
        "You did it! Your hard work, dedication, and perseverance have paid off. Congratulations on your graduation — the world is yours now! 🎓🌍",
        "This is just the beginning of an incredible journey. Congratulations, graduate! Go change the world — I know you will. 🏆✨",
        "From late nights studying to walking across that stage — what a journey! So proud of you. The future holds amazing things! 🎓🚀",
    ],
    "🎊 New Year": [
        "As the clock strikes midnight, I wish you a year filled with new beginnings, bright opportunities, and boundless joy. Happy New Year! 🎊🎆",
        "May this new year bring you everything you have been hoping for — success, love, health, and countless beautiful memories. Cheers! 🥂✨",
        "Here's to new adventures, fresh starts, and a year that's even better than the last. Happy New Year! 🎇🌟",
    ],
    "💼 Promotion": [
        "Your hard work and talent have finally been recognised! Congratulations on your well-deserved promotion. The sky is the limit! 💼🚀",
        "This promotion is just one of many milestones ahead of you. So proud of everything you have achieved. Onwards and upwards! 🌟💫",
        "They saw what I always knew — that you're absolutely brilliant. Congratulations on your promotion. You deserve every bit of it! 🥂🎉",
    ],
    "🌸 Festival": [
        "Wishing you and your family a festival full of light, laughter, love, and sweet moments to last a lifetime. 🌸✨",
        "May this festive season bring joy to your home, warmth to your heart, and blessings beyond measure. Wonderful celebrations ahead! 🎊",
        "Festivals remind us of the beauty of togetherness. Sending you lots of love and warm wishes on this auspicious occasion! 🌺💫",
    ],
    "❤️ Just Love": [
        "You make every ordinary moment feel extraordinary. Just wanted you to know how deeply loved and cherished you truly are. ❤️",
        "Words can barely capture how much you mean to me. Sending you all my love, wrapped in a thousand warm hugs. 💕✨",
        "In a world full of people, you're my favourite. Thank you for being you — I love you more than you'll ever know. 🥰❤️",
    ],
    "🏥 Get Well": [
        "Sending you the warmest wishes and a whole lot of healing energy. Rest, recover, and know that everyone is rooting for you! 🏥💛",
        "May each day bring you more strength, more comfort, and more smiles. Get well soon — we all miss your wonderful energy! 🌻",
        "Take it one day at a time. You are stronger than you know, and brighter days are just around the corner. Get well soon! 💪✨",
    ],
}

# ── animation HTML builder ─────────────────────────────────────────────────────

def build_wish_html(wish: dict) -> str:
    wtype = wish.get("type", "🎂 Birthday")
    meta  = WISH_TYPES.get(wtype, WISH_TYPES["🎂 Birthday"])
    anim  = meta["anim"]
    color = meta["color"]
    emoji = meta["emoji"]
    to    = wish.get("to", "Friend")
    frm   = wish.get("frm", "Someone Special")
    msg   = (wish.get("msg", "")
             .replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace("'", "&#39;").replace('"', "&quot;"))
    title = wish.get("title", wtype)

    if anim == "birthday":
        particle_js = """
const colors=['#f9c74f','#f8961e','#f3722c','#e63946','#90be6d','#43aa8b','#4cc9f0','#ff99c8'];
const items=[];
for(let i=0;i<130;i++){
    items.push({
        x:Math.random()*W,y:-30-Math.random()*300,
        r:Math.random()*9+4,dx:(Math.random()-.5)*2.2,dy:Math.random()*2+.7,
        rot:Math.random()*360,drot:(Math.random()-.5)*5,
        color:colors[Math.floor(Math.random()*colors.length)],
        balloon:Math.random()<.35
    });
}
function draw(ctx,p){
    ctx.save();ctx.translate(p.x,p.y);ctx.rotate(p.rot*Math.PI/180);
    if(p.balloon){
        ctx.strokeStyle=p.color;ctx.lineWidth=2;
        ctx.beginPath();ctx.ellipse(0,-p.r*2.5,p.r,p.r*1.8,0,0,Math.PI*2);ctx.stroke();
        ctx.beginPath();ctx.moveTo(0,-p.r*.7);ctx.lineTo(0,p.r*3.5);ctx.stroke();
        ctx.beginPath();ctx.arc(0,p.r*3.5,2.5,0,Math.PI*2);
        ctx.fillStyle=p.color;ctx.fill();
    } else {
        ctx.fillStyle=p.color;
        ctx.fillRect(-p.r/2,-p.r/2,p.r,p.r*2.5);
    }
    ctx.restore();
}
(function animate(){
    ctx.clearRect(0,0,W,H);
    items.forEach(p=>{p.x+=p.dx;p.y+=p.dy;p.rot+=p.drot;if(p.y>H+40){p.y=-30;p.x=Math.random()*W;}draw(ctx,p);});
    requestAnimationFrame(animate);
})();"""

    elif anim in ("anniversary", "love"):
        particle_js = """
const items=[];
const hc=['#e63946','#f72585','#ff99c8','#ffb3c1','#ff4d6d','#fff0f3'];
for(let i=0;i<90;i++) items.push({x:Math.random()*W,y:H+30,size:Math.random()*24+7,dx:(Math.random()-.5)*1.3,dy:-(Math.random()*1.8+.4),op:Math.random()*.7+.3,color:hc[Math.floor(Math.random()*hc.length)]});
function heartPath(ctx,x,y,s){ctx.beginPath();ctx.moveTo(x,y);ctx.bezierCurveTo(x,y-s*.4,x-s*.7,y-s*.7,x-s*.7,y-s*.3);ctx.bezierCurveTo(x-s*.7,y+s*.1,x,y+s*.5,x,y+s*.7);ctx.bezierCurveTo(x,y+s*.5,x+s*.7,y+s*.1,x+s*.7,y-s*.3);ctx.bezierCurveTo(x+s*.7,y-s*.7,x,y-s*.4,x,y);ctx.closePath();}
(function animate(){
    ctx.clearRect(0,0,W,H);
    items.forEach(p=>{p.x+=p.dx;p.y+=p.dy;if(p.y<-50){p.y=H+30;p.x=Math.random()*W;}ctx.save();ctx.globalAlpha=p.op;ctx.fillStyle=p.color;heartPath(ctx,p.x,p.y,p.size);ctx.fill();ctx.restore();});
    requestAnimationFrame(animate);
})();"""

    elif anim == "newyear":
        particle_js = """
const sparks=[];
function burst(ox,oy,c){for(let i=0;i<50;i++){const a=Math.random()*Math.PI*2,sp=Math.random()*7+2;sparks.push({x:ox,y:oy,dx:Math.cos(a)*sp,dy:Math.sin(a)*sp,life:1,color:c,r:Math.random()*4+1.5});}}
const cols=['#f9c74f','#f8961e','#4cc9f0','#f72585','#90e0ef','#ffffff','#43aa8b'];
setInterval(()=>burst(Math.random()*W,Math.random()*(H*.65),cols[Math.floor(Math.random()*cols.length)]),550);
burst(W*.3,H*.25,'#f9c74f');burst(W*.7,H*.35,'#f72585');
(function animate(){
    ctx.fillStyle='rgba(13,13,26,.17)';ctx.fillRect(0,0,W,H);
    for(let i=sparks.length-1;i>=0;i--){const s=sparks[i];s.x+=s.dx;s.y+=s.dy;s.dy+=.13;s.life-=.017;ctx.save();ctx.globalAlpha=Math.max(0,s.life);ctx.fillStyle=s.color;ctx.beginPath();ctx.arc(s.x,s.y,s.r*s.life,0,Math.PI*2);ctx.fill();ctx.restore();if(s.life<=0)sparks.splice(i,1);}
    requestAnimationFrame(animate);
})();"""

    elif anim == "graduation":
        particle_js = """
const caps=[];
for(let i=0;i<70;i++) caps.push({x:Math.random()*W,y:-50-Math.random()*400,size:Math.random()*14+7,dx:(Math.random()-.5)*1.8,dy:Math.random()*1.6+.4,rot:Math.random()*360,drot:(Math.random()-.5)*3,color:['#4cc9f0','#f9c74f','#90be6d','#ffffff','#f72585'][Math.floor(Math.random()*5)]});
function drawCap(ctx,p){ctx.save();ctx.translate(p.x,p.y);ctx.rotate(p.rot*Math.PI/180);ctx.fillStyle=p.color;ctx.fillRect(-p.size,-p.size*.3,p.size*2,p.size*.6);ctx.beginPath();ctx.moveTo(-p.size*.8,-p.size*.3);ctx.lineTo(0,-p.size*1.2);ctx.lineTo(p.size*.8,-p.size*.3);ctx.fill();ctx.strokeStyle=p.color;ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(p.size*.6,-p.size*.3);ctx.lineTo(p.size*.6,p.size*.9);ctx.stroke();ctx.restore();}
(function animate(){ctx.clearRect(0,0,W,H);caps.forEach(p=>{p.x+=p.dx;p.y+=p.dy;p.rot+=p.drot;if(p.y>H+40){p.y=-50;p.x=Math.random()*W;}drawCap(ctx,p);});requestAnimationFrame(animate);})();"""

    else:
        particle_js = """
const colors=['#f9c74f','#f8961e','#4cc9f0','#f72585','#90be6d','#e63946','#ffffff','#43aa8b'];
const items=[];
for(let i=0;i<115;i++) items.push({x:Math.random()*W,y:-30-Math.random()*300,r:Math.random()*9+3,dx:(Math.random()-.5)*2,dy:Math.random()*2+.5,rot:Math.random()*360,drot:(Math.random()-.5)*5,color:colors[Math.floor(Math.random()*colors.length)],star:Math.random()<.4});
function drawShape(ctx,p){ctx.save();ctx.translate(p.x,p.y);ctx.rotate(p.rot*Math.PI/180);ctx.fillStyle=p.color;ctx.globalAlpha=.9;if(p.star){ctx.beginPath();for(let j=0;j<5;j++){const a=j*Math.PI*.4-Math.PI/2,b=a+Math.PI*.2;ctx.lineTo(Math.cos(a)*p.r,Math.sin(a)*p.r);ctx.lineTo(Math.cos(b)*p.r*.45,Math.sin(b)*p.r*.45);}ctx.closePath();ctx.fill();}else{ctx.fillRect(-p.r*.5,-p.r*.5,p.r,p.r*2.2);}ctx.restore();}
(function animate(){ctx.clearRect(0,0,W,H);items.forEach(p=>{p.x+=p.dx;p.y+=p.dy;p.rot+=p.drot;if(p.y>H+40){p.y=-30;p.x=Math.random()*W;}drawShape(ctx,p);});requestAnimationFrame(animate);})();"""

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Lato:wght@300;400;700&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:linear-gradient(135deg,#0d0d1a 0%,#1a0a2e 55%,#0a1a0d 100%);min-height:100vh;display:flex;align-items:center;justify-content:center;overflow:hidden;font-family:'Lato',sans-serif;}}
canvas{{position:fixed;top:0;left:0;pointer-events:none;z-index:0}}
.card{{position:relative;z-index:10;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.15);border-radius:28px;padding:clamp(1.8rem,5vw,3.2rem) clamp(1.4rem,5vw,2.8rem);max-width:540px;width:90vw;text-align:center;backdrop-filter:blur(20px);box-shadow:0 25px 80px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.12);animation:cardIn .9s cubic-bezier(.22,1,.36,1) both;}}
@keyframes cardIn{{from{{opacity:0;transform:translateY(40px) scale(.95)}}to{{opacity:1;transform:none}}}}
.big-emoji{{font-size:clamp(3rem,8vw,4.8rem);display:block;margin-bottom:.5rem;animation:bounce 1.8s ease-in-out infinite}}
@keyframes bounce{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-12px)}}}}
.wish-title{{font-family:'Playfair Display',serif;font-size:clamp(.9rem,3vw,1.2rem);font-weight:400;letter-spacing:.16em;text-transform:uppercase;color:{color};margin-bottom:.35rem;opacity:.9;}}
.to-name{{font-family:'Playfair Display',serif;font-size:clamp(2rem,7vw,3.6rem);font-weight:700;background:linear-gradient(135deg,{color},#ffffff,{color});background-size:200% auto;-webkit-background-clip:text;-webkit-text-fill-color:transparent;animation:shine 3s linear infinite;margin-bottom:1rem;line-height:1.15;}}
@keyframes shine{{to{{background-position:200% center}}}}
.divider{{height:1px;background:linear-gradient(90deg,transparent,{color},transparent);margin:.8rem 0 1.2rem;opacity:.5}}
.message{{font-size:clamp(.95rem,2.6vw,1.1rem);line-height:1.8;color:#e0e0f0;font-weight:300;white-space:pre-wrap;max-height:180px;overflow-y:auto;padding-right:4px}}
.from-line{{margin-top:1.4rem;font-size:.88rem;color:#9999bb;letter-spacing:.05em}}
.from-name{{font-family:'Playfair Display',serif;font-style:italic;font-size:1.1rem;color:{color}}}
.sparkles{{display:flex;justify-content:center;gap:.5rem;margin-top:1rem;font-size:1.3rem;animation:fadeIn 2s ease 1.2s both}}
@keyframes fadeIn{{from{{opacity:0}}to{{opacity:1}}}}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div class="card">
  <span class="big-emoji">{emoji}</span>
  <div class="wish-title">{title}</div>
  <div class="to-name">Dear {to}</div>
  <div class="divider"></div>
  <div class="message">{msg}</div>
  <div class="from-line">With love &amp; warmth,<br><span class="from-name">{frm}</span></div>
  <div class="sparkles">✨🎉✨🎊✨</div>
</div>
<script>
const canvas=document.getElementById('c');
const ctx=canvas.getContext('2d');
let W=window.innerWidth,H=window.innerHeight;
canvas.width=W;canvas.height=H;
window.addEventListener('resize',()=>{{W=window.innerWidth;H=window.innerHeight;canvas.width=W;canvas.height=H;}});
{particle_js}
</script>
</body>
</html>"""

# ── share sheet component ─────────────────────────────────────────────────────

def _sbtn(bg: str, dark: bool = False) -> str:
    txt = "#1a1a2e" if dark else "white"
    return (f"background:{bg};color:{txt};border:none;border-radius:10px;"
            "padding:8px 14px;font-size:.84rem;font-weight:700;cursor:pointer;"
            "display:inline-flex;align-items:center;gap:6px;"
            "font-family:'Lato',sans-serif;white-space:nowrap;"
            "transition:opacity .15s,transform .12s;")

def share_sheet_html(wish_url: str) -> str:
    eu = wish_url.replace("'", "%27")
    wa  = f"https://wa.me/?text={eu}"
    tg  = f"https://t.me/share/url?url={eu}&text=I%20made%20you%20a%20wish%20%E2%9C%A8"
    fb  = f"https://www.facebook.com/sharer/sharer.php?u={eu}"
    tw  = f"https://twitter.com/intent/tweet?url={eu}&text=Sending%20you%20a%20magical%20wish%20%E2%9C%A8"
    ml  = f"mailto:?subject=A%20Special%20Wish%20For%20You%20%E2%9C%A8&body=Open%20your%20wish%3A%20{eu}"

    wa_svg  = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.149-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347zM12 0C5.373 0 0 5.373 0 12c0 2.127.558 4.126 1.533 5.862L.054 23.7a.75.75 0 00.92.92l5.925-1.477A11.95 11.95 0 0012 24c6.627 0 12-5.373 12-12S18.627 0 12 0zm0 22c-1.853 0-3.6-.504-5.1-1.384l-.36-.213-3.737.93.953-3.648-.234-.375A9.96 9.96 0 012 12C2 6.477 6.477 2 12 2s10 4.477 10 10-4.477 10-10 10z"/></svg>'
    tg_svg  = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0C5.373 0 0 5.373 0 12s5.373 12 12 12 12-5.373 12-12S18.627 0 12 0zm5.562 8.248l-1.97 9.289c-.145.658-.537.818-1.084.508l-3-2.21-1.447 1.394c-.16.16-.295.295-.605.295l.213-3.053 5.56-5.023c.242-.213-.054-.333-.373-.12l-6.871 4.326-2.962-.924c-.643-.204-.657-.643.136-.953l11.57-4.461c.537-.194 1.006.131.833.932z"/></svg>'
    fb_svg  = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M24 12.073C24 5.405 18.627 0 12 0S0 5.405 0 12.073C0 18.1 4.388 23.094 10.125 24v-8.437H7.078v-3.49h3.047V9.41c0-3.025 1.792-4.697 4.533-4.697 1.312 0 2.686.236 2.686.236v2.971h-1.514c-1.491 0-1.956.93-1.956 1.886v2.267h3.328l-.532 3.49h-2.796V24C19.612 23.094 24 18.1 24 12.073z"/></svg>'
    tw_svg  = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-4.714-6.231-5.401 6.231H2.748l7.73-8.835L1.254 2.25H8.08l4.253 5.622zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>'
    ml_svg  = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4l-8 5-8-5V6l8 5 8-5v2z"/></svg>'
    cp_svg  = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>'
    sh_svg  = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M18 16.08c-.76 0-1.44.3-1.96.77L8.91 12.7c.05-.23.09-.46.09-.7s-.04-.47-.09-.7l7.05-4.11c.54.5 1.25.81 2.04.81 1.66 0 3-1.34 3-3s-1.34-3-3-3-3 1.34-3 3c0 .24.04.47.09.7L8.04 9.81C7.5 9.31 6.79 9 6 9c-1.66 0-3 1.34-3 3s1.34 3 3 3c.79 0 1.5-.31 2.04-.81l7.12 4.16c-.05.21-.08.43-.08.65 0 1.61 1.31 2.92 2.92 2.92s2.92-1.31 2.92-2.92-1.31-2.92-2.92-2.92z"/></svg>'

    safe_js_url = wish_url.replace("\\", "\\\\").replace("'", "\\'")

    return f"""
<div style="font-family:'Lato',sans-serif;padding:6px 0 2px;">
  <p style="color:#8888aa;font-size:.78rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin:0 0 10px;">📤 Share Wish</p>
  <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
    <a href="{wa}" target="_blank" style="text-decoration:none;"><button style="{_sbtn('#25D366')}">{wa_svg}WhatsApp</button></a>
    <a href="{tg}" target="_blank" style="text-decoration:none;"><button style="{_sbtn('#2CA5E0')}">{tg_svg}Telegram</button></a>
    <a href="{fb}" target="_blank" style="text-decoration:none;"><button style="{_sbtn('#1877F2')}">{fb_svg}Facebook</button></a>
    <a href="{tw}" target="_blank" style="text-decoration:none;"><button style="{_sbtn('#000000')}">{tw_svg}X / Twitter</button></a>
    <a href="{ml}" style="text-decoration:none;"><button style="{_sbtn('#EA4335')}">{ml_svg}Email</button></a>
    <button id="cpbtn" onclick="copyLink()" style="{_sbtn('#f9c74f', dark=True)}">{cp_svg}<span id="cptxt">Copy Link</span></button>
    <button id="nativebtn" onclick="nativeShare()" style="display:none;{_sbtn('#555577')}">{sh_svg}More</button>
  </div>
</div>
<script>
const WISH_URL = '{safe_js_url}';
function copyLink(){{
    navigator.clipboard.writeText(WISH_URL).then(()=>{{
        document.getElementById('cptxt').textContent='Copied ✓';
        document.getElementById('cpbtn').style.background='#43aa8b';
        document.getElementById('cpbtn').style.color='white';
        setTimeout(()=>{{
            document.getElementById('cptxt').textContent='Copy Link';
            document.getElementById('cpbtn').style.background='#f9c74f';
            document.getElementById('cpbtn').style.color='#1a1a2e';
        }},2400);
    }}).catch(()=>{{
        prompt('Copy this link:', WISH_URL);
    }});
}}
function nativeShare(){{
    navigator.share({{title:'A Wish For You ✨', url:WISH_URL}}).catch(()=>{{}});
}}
if(navigator.share) document.getElementById('nativebtn').style.display='inline-flex';
</script>"""

# ── CREATOR PAGE ──────────────────────────────────────────────────────────────

def creator_page():
    if "msg_text" not in st.session_state:
        st.session_state.msg_text = ""
    if "last_type" not in st.session_state:
        st.session_state.last_type = None

    st.markdown("""
    <div class="wish-header">
        <h1>✨ WishMagic</h1>
        <p>Craft a magical wish link and share it with someone you love 💌</p>
    </div>""", unsafe_allow_html=True)

    wish_type = st.selectbox("🎁 What's the occasion?", list(WISH_TYPES.keys()), index=0)

    col1, col2 = st.columns(2)
    with col1:
        to_name = st.text_input("👤 Recipient's name", placeholder="e.g. Priya")
    with col2:
        from_name = st.text_input("🙋 Your name", placeholder="e.g. Rohan")

    custom_title = st.text_input("🏷️ Custom title (optional)",
                                  placeholder="e.g. Happy Birthday, Priya!")

    # ── auto-wish suggestion buttons ──
    suggestions = AUTO_WISHES.get(wish_type, [])
    st.markdown('<div class="suggestion-label">💡 Quick suggestions — click to use</div>',
                unsafe_allow_html=True)
    s_cols = st.columns(len(suggestions))
    for idx, (col, sug) in enumerate(zip(s_cols, suggestions)):
        with col:
            preview = sug[:32] + "…"
            if st.button(f"✦ Wish {idx+1}", key=f"sug_{wish_type}_{idx}", help=sug):
                st.session_state.msg_text = sug
                st.rerun()

    message = st.text_area(
        "💬 Your heartfelt message",
        value=st.session_state.msg_text,
        placeholder="Write something beautiful from your heart…",
        height=145,
    )
    st.session_state.msg_text = message

    st.markdown("<br>", unsafe_allow_html=True)
    generate = st.button("🪄 Generate Wish Link")

    if generate:
        if not to_name.strip():
            st.warning("Please enter the recipient's name."); return
        if not from_name.strip():
            st.warning("Please enter your name."); return
        if not message.strip():
            st.warning("Please write a message."); return

        wish_data = {
            "type":  wish_type,
            "to":    to_name.strip(),
            "frm":   from_name.strip(),
            "title": custom_title.strip() or wish_type.split(" ", 1)[-1],
            "msg":   message.strip(),
        }
        token = encode_wish(wish_data)

        try:
            base_url = st.context.url.split("?")[0]
        except Exception:
            base_url = "http://wishme.streamlit.app"

        wish_url = f"{base_url}?wish={token}"

        st.markdown('<div class="success-banner">🎉 Your wish link is ready! Share it below 👇</div>',
                    unsafe_allow_html=True)

        # Share sheet — no raw link preview exposed
        st.components.v1.html(share_sheet_html(wish_url), height=88, scrolling=False)

        st.markdown("#### 👀 Preview")
        st.components.v1.html(build_wish_html(wish_data), height=530, scrolling=False)

# ── VIEWER PAGE ───────────────────────────────────────────────────────────────

def viewer_page(token: str):
    wish = decode_wish(token)
    if wish is None:
        st.error("❌ This wish link is invalid or has been tampered with.")
        if st.button("🏠 Create your own wish"):
            st.query_params.clear(); st.rerun()
        return

    st.components.v1.html(build_wish_html(wish), height=660, scrolling=False)
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        if st.button("💌 Create your own wish →"):
            st.query_params.clear(); st.rerun()

# ── ROUTER ─────────────────────────────────────────────────────────────────────

params = st.query_params
if "wish" in params:
    viewer_page(params["wish"])
else:
    creator_page()
