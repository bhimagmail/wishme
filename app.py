import streamlit as st
import base64
import json
import urllib.parse

st.set_page_config(
    page_title="WishMagic ✨",
    page_icon="🎉",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── helpers ──────────────────────────────────────────────────────────────────

def encode_wish(data: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(data).encode()).decode()

def decode_wish(token: str) -> dict | None:
    try:
        return json.loads(base64.urlsafe_b64decode(token.encode()).decode())
    except Exception:
        return None

# ── global CSS ────────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Lato:wght@300;400;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Lato', sans-serif;
}
.stApp { background: #0d0d1a; }

/* hide default streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem !important; max-width: 720px; }

/* ---- creator form styles ---- */
.wish-header {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
}
.wish-header h1 {
    font-family: 'Playfair Display', serif;
    font-size: clamp(2rem, 6vw, 3.4rem);
    background: linear-gradient(135deg, #f9c74f, #f8961e, #f3722c, #e63946);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    line-height: 1.2;
}
.wish-header p {
    color: #8888aa;
    font-size: 1.05rem;
    margin-top: .5rem;
}

/* form card */
.form-card {
    background: rgba(255,255,255,.05);
    border: 1px solid rgba(255,255,255,.1);
    border-radius: 20px;
    padding: 2rem;
    backdrop-filter: blur(12px);
}

/* override streamlit label colours */
label { color: #ccccee !important; font-size: .93rem !important; font-weight: 600 !important; }
.stTextInput>div>div>input,
.stTextArea>div>div>textarea,
.stSelectbox>div>div>div {
    background: rgba(255,255,255,.08) !important;
    border: 1px solid rgba(255,255,255,.15) !important;
    border-radius: 10px !important;
    color: #f0f0ff !important;
    font-family: 'Lato', sans-serif !important;
}
.stTextInput>div>div>input::placeholder,
.stTextArea>div>div>textarea::placeholder { color: #666688 !important; }
.stTextInput>div>div>input:focus,
.stTextArea>div>div>textarea:focus {
    border-color: #f9c74f !important;
    box-shadow: 0 0 0 2px rgba(249,199,79,.25) !important;
}

/* select box arrow */
.stSelectbox svg { fill: #f9c74f !important; }

/* primary button */
.stButton>button {
    width: 100%;
    background: linear-gradient(135deg, #f9c74f, #f3722c) !important;
    color: #1a1a2e !important;
    font-family: 'Lato', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    border: none !important;
    border-radius: 12px !important;
    padding: .75rem 1.5rem !important;
    letter-spacing: .04em;
    cursor: pointer;
    transition: transform .15s, box-shadow .15s;
}
.stButton>button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(249,199,79,.35) !important;
}

/* link box */
.link-box {
    background: rgba(249,199,79,.1);
    border: 1px solid rgba(249,199,79,.4);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    word-break: break-all;
    color: #f9c74f;
    font-size: .9rem;
    margin: .75rem 0;
    font-family: 'Lato', monospace;
}

/* wish-type pills for emoji */
.type-emoji { font-size: 1.6rem; margin-right: .4rem; }

/* ---- view page ---- */
.view-outer {
    position: relative;
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)

# ── wish type metadata ─────────────────────────────────────────────────────

WISH_TYPES = {
    "🎂 Birthday":     {"emoji": "🎂", "color": "#f9c74f", "anim": "birthday"},
    "💑 Anniversary":  {"emoji": "💑", "color": "#e63946", "anim": "anniversary"},
    "🎓 Graduation":   {"emoji": "🎓", "color": "#4cc9f0", "anim": "graduation"},
    "🎊 New Year":     {"emoji": "🎊", "color": "#f8961e", "anim": "newyear"},
    "💼 Promotion":    {"emoji": "💼", "color": "#43aa8b", "anim": "promotion"},
    "🌸 Festival":     {"emoji": "🌸", "color": "#f72585", "anim": "festival"},
    "❤️ Just Love":    {"emoji": "❤️", "color": "#e63946", "anim": "love"},
    "🏥 Get Well":     {"emoji": "🏥", "color": "#90e0ef", "anim": "getwell"},
}

# ── animation HTML builder ────────────────────────────────────────────────────

def build_wish_html(wish: dict) -> str:
    wtype  = wish.get("type", "🎂 Birthday")
    meta   = WISH_TYPES.get(wtype, WISH_TYPES["🎂 Birthday"])
    anim   = meta["anim"]
    color  = meta["color"]
    emoji  = meta["emoji"]
    to     = wish.get("to", "Friend")
    frm    = wish.get("frm", "Someone Special")
    msg    = wish.get("msg", "")
    title  = wish.get("title", wtype)

    # ---- particle / canvas snippet per animation type ----
    if anim == "birthday":
        particle_js = """
        const colors=['#f9c74f','#f8961e','#f3722c','#e63946','#90be6d','#43aa8b','#4cc9f0','#ff99c8'];
        const shapes=['confetti','balloon'];
        const items=[];
        for(let i=0;i<120;i++){
            items.push({
                x:Math.random()*W, y:-30-Math.random()*200,
                r:Math.random()*8+4,
                dx:(Math.random()-.5)*2,
                dy:Math.random()*2+.8,
                rot:Math.random()*360,
                drot:(Math.random()-.5)*4,
                color:colors[Math.floor(Math.random()*colors.length)],
                shape:shapes[Math.floor(Math.random()*shapes.length)],
                opacity:1
            });
        }
        function drawItem(ctx,p){
            ctx.save();
            ctx.translate(p.x,p.y);
            ctx.rotate(p.rot*Math.PI/180);
            ctx.globalAlpha=p.opacity;
            if(p.shape==='confetti'){
                ctx.fillStyle=p.color;
                ctx.fillRect(-p.r/2,-p.r/2,p.r,p.r*2.5);
            } else {
                ctx.strokeStyle=p.color;
                ctx.lineWidth=2;
                ctx.beginPath();
                ctx.ellipse(0,-p.r*2.5,p.r,p.r*1.8,0,0,Math.PI*2);
                ctx.stroke();
                ctx.beginPath();
                ctx.moveTo(0,-p.r*.7);
                ctx.lineTo(0,p.r*3);
                ctx.stroke();
            }
            ctx.restore();
        }
        function animate(){
            ctx.clearRect(0,0,W,H);
            items.forEach(p=>{
                p.x+=p.dx; p.y+=p.dy; p.rot+=p.drot;
                if(p.y>H+40){ p.y=-30; p.x=Math.random()*W; }
                drawItem(ctx,p);
            });
            requestAnimationFrame(animate);
        }
        animate();
        """
    elif anim in ("anniversary","love"):
        particle_js = """
        const items=[];
        const heartColors=['#e63946','#f72585','#ff99c8','#ffb3c1','#ff4d6d'];
        for(let i=0;i<80;i++){
            items.push({
                x:Math.random()*W, y:H+30,
                size:Math.random()*22+8,
                dx:(Math.random()-.5)*1.2,
                dy:-(Math.random()*1.5+.4),
                opacity:Math.random()*.6+.4,
                color:heartColors[Math.floor(Math.random()*heartColors.length)]
            });
        }
        function heartPath(ctx,x,y,s){
            ctx.beginPath();
            ctx.moveTo(x,y);
            ctx.bezierCurveTo(x,y-s*.4,x-s*.7,y-s*.7,x-s*.7,y-s*.3);
            ctx.bezierCurveTo(x-s*.7,y+s*.1,x,y+s*.5,x,y+s*.7);
            ctx.bezierCurveTo(x,y+s*.5,x+s*.7,y+s*.1,x+s*.7,y-s*.3);
            ctx.bezierCurveTo(x+s*.7,y-s*.7,x,y-s*.4,x,y);
            ctx.closePath();
        }
        function animate(){
            ctx.clearRect(0,0,W,H);
            items.forEach(p=>{
                p.x+=p.dx; p.y+=p.dy;
                if(p.y<-40){ p.y=H+30; p.x=Math.random()*W; }
                ctx.save();
                ctx.globalAlpha=p.opacity;
                ctx.fillStyle=p.color;
                heartPath(ctx,p.x,p.y,p.size);
                ctx.fill();
                ctx.restore();
            });
            requestAnimationFrame(animate);
        }
        animate();
        """
    elif anim == "newyear":
        particle_js = """
        const sparks=[];
        function burst(ox,oy,c){
            for(let i=0;i<40;i++){
                const a=Math.random()*Math.PI*2;
                const sp=Math.random()*6+2;
                sparks.push({x:ox,y:oy,dx:Math.cos(a)*sp,dy:Math.sin(a)*sp,life:1,color:c,r:Math.random()*4+2});
            }
        }
        const cols=['#f9c74f','#f8961e','#4cc9f0','#f72585','#90e0ef','#ffffff'];
        setInterval(()=>burst(Math.random()*W,Math.random()*(H*.6),cols[Math.floor(Math.random()*cols.length)]),600);
        burst(W/2,H/3,'#f9c74f');
        function animate(){
            ctx.fillStyle='rgba(13,13,26,.18)';
            ctx.fillRect(0,0,W,H);
            for(let i=sparks.length-1;i>=0;i--){
                const s=sparks[i];
                s.x+=s.dx; s.y+=s.dy; s.dy+=.12; s.life-=.018;
                ctx.save();
                ctx.globalAlpha=Math.max(0,s.life);
                ctx.fillStyle=s.color;
                ctx.beginPath();
                ctx.arc(s.x,s.y,s.r*s.life,0,Math.PI*2);
                ctx.fill();
                ctx.restore();
                if(s.life<=0) sparks.splice(i,1);
            }
            requestAnimationFrame(animate);
        }
        animate();
        """
    elif anim == "graduation":
        particle_js = """
        const caps=[];
        for(let i=0;i<60;i++){
            caps.push({
                x:Math.random()*W, y:-40-Math.random()*300,
                size:Math.random()*14+8,
                dx:(Math.random()-.5)*1.5,
                dy:Math.random()*1.5+.5,
                rot:Math.random()*360,
                drot:(Math.random()-.5)*3,
                color:['#4cc9f0','#f9c74f','#90be6d','#ffffff'][Math.floor(Math.random()*4)]
            });
        }
        function drawCap(ctx,p){
            ctx.save();
            ctx.translate(p.x,p.y);
            ctx.rotate(p.rot*Math.PI/180);
            ctx.fillStyle=p.color;
            ctx.fillRect(-p.size,-p.size*.3,p.size*2,p.size*.6);
            ctx.beginPath();
            ctx.moveTo(-p.size*.8,-p.size*.3);
            ctx.lineTo(0,-p.size*1.2);
            ctx.lineTo(p.size*.8,-p.size*.3);
            ctx.fill();
            ctx.strokeStyle=p.color;
            ctx.lineWidth=1.5;
            ctx.beginPath();
            ctx.moveTo(p.size*.6,-p.size*.3);
            ctx.lineTo(p.size*.6,p.size*.8);
            ctx.stroke();
            ctx.restore();
        }
        function animate(){
            ctx.clearRect(0,0,W,H);
            caps.forEach(p=>{
                p.x+=p.dx; p.y+=p.dy; p.rot+=p.drot;
                if(p.y>H+40){ p.y=-40; p.x=Math.random()*W; }
                drawCap(ctx,p);
            });
            requestAnimationFrame(animate);
        }
        animate();
        """
    else:  # festival / promotion / getwell / default
        particle_js = """
        const items=[];
        const colors=['#f9c74f','#f8961e','#4cc9f0','#f72585','#90be6d','#e63946','#ffffff'];
        for(let i=0;i<100;i++){
            items.push({
                x:Math.random()*W, y:-30-Math.random()*200,
                r:Math.random()*9+3,
                dx:(Math.random()-.5)*2,
                dy:Math.random()*2+.5,
                rot:Math.random()*360,
                drot:(Math.random()-.5)*5,
                color:colors[Math.floor(Math.random()*colors.length)],
                opacity:1
            });
        }
        function animate(){
            ctx.clearRect(0,0,W,H);
            items.forEach(p=>{
                p.x+=p.dx; p.y+=p.dy; p.rot+=p.drot;
                if(p.y>H+40){ p.y=-30; p.x=Math.random()*W; }
                ctx.save();
                ctx.translate(p.x,p.y);
                ctx.rotate(p.rot*Math.PI/180);
                ctx.globalAlpha=.9;
                ctx.fillStyle=p.color;
                ctx.beginPath();
                ctx.arc(0,0,p.r,0,Math.PI*2);
                ctx.fill();
                ctx.restore();
            });
            requestAnimationFrame(animate);
        }
        animate();
        """

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Lato:wght@300;400;700&display=swap" rel="stylesheet">
<style>
*{{ margin:0; padding:0; box-sizing:border-box; }}
body{{
    background:linear-gradient(135deg,#0d0d1a 0%,#1a0a2e 50%,#0d1a0d 100%);
    min-height:100vh;
    display:flex;
    align-items:center;
    justify-content:center;
    overflow:hidden;
    font-family:'Lato',sans-serif;
}}
canvas{{
    position:fixed;
    top:0;left:0;
    pointer-events:none;
    z-index:0;
}}
.card{{
    position:relative;
    z-index:10;
    background:rgba(255,255,255,.07);
    border:1px solid rgba(255,255,255,.15);
    border-radius:28px;
    padding:clamp(2rem,5vw,3.5rem) clamp(1.5rem,5vw,3rem);
    max-width:560px;
    width:90vw;
    text-align:center;
    backdrop-filter:blur(20px);
    box-shadow:0 25px 80px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.12);
    animation:cardIn .9s cubic-bezier(.22,1,.36,1) both;
}}
@keyframes cardIn{{
    from{{opacity:0;transform:translateY(40px) scale(.95)}}
    to{{opacity:1;transform:none}}
}}
.big-emoji{{
    font-size:clamp(3rem,8vw,5rem);
    display:block;
    margin-bottom:.6rem;
    animation:bounce 1.8s ease-in-out infinite;
}}
@keyframes bounce{{
    0%,100%{{transform:translateY(0)}}
    50%{{transform:translateY(-12px)}}
}}
.wish-title{{
    font-family:'Playfair Display',serif;
    font-size:clamp(1rem,3.5vw,1.3rem);
    font-weight:400;
    letter-spacing:.15em;
    text-transform:uppercase;
    color:{color};
    margin-bottom:.4rem;
    opacity:.9;
}}
.to-name{{
    font-family:'Playfair Display',serif;
    font-size:clamp(2.2rem,7vw,3.8rem);
    font-weight:700;
    background:linear-gradient(135deg,{color},#ffffff,{color});
    background-size:200% auto;
    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent;
    animation:shine 3s linear infinite;
    margin-bottom:1.2rem;
    line-height:1.15;
}}
@keyframes shine{{
    to{{background-position:200% center}}
}}
.divider{{
    height:1px;
    background:linear-gradient(90deg,transparent,{color},transparent);
    margin:1rem 0 1.4rem;
    opacity:.5;
}}
.message{{
    font-size:clamp(1rem,2.8vw,1.15rem);
    line-height:1.75;
    color:#e0e0f0;
    font-weight:300;
    white-space:pre-wrap;
    max-height:200px;
    overflow-y:auto;
    padding-right:4px;
}}
.from-line{{
    margin-top:1.6rem;
    font-size:.9rem;
    color:#9999bb;
    letter-spacing:.06em;
}}
.from-name{{
    font-family:'Playfair Display',serif;
    font-style:italic;
    font-size:1.15rem;
    color:{color};
}}
.sparkles{{
    display:flex;
    justify-content:center;
    gap:.5rem;
    margin-top:1.2rem;
    font-size:1.4rem;
    animation:fadeIn 2s ease 1s both;
}}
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
    <div class="from-line">With love &amp; warmth,<br>
        <span class="from-name">{frm}</span>
    </div>
    <div class="sparkles">✨🎉✨🎊✨</div>
</div>
<script>
const canvas=document.getElementById('c');
const ctx=canvas.getContext('2d');
let W=window.innerWidth, H=window.innerHeight;
canvas.width=W; canvas.height=H;
window.addEventListener('resize',()=>{{
    W=window.innerWidth; H=window.innerHeight;
    canvas.width=W; canvas.height=H;
}});
{particle_js}
</script>
</body>
</html>
"""

# ── CREATOR PAGE ──────────────────────────────────────────────────────────────

def creator_page():
    st.markdown("""
    <div class="wish-header">
        <h1>✨ WishMagic</h1>
        <p>Craft a magical wish link and share it with someone you love 💌</p>
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        wish_type = st.selectbox(
            "🎁 What's the occasion?",
            list(WISH_TYPES.keys()),
            index=0,
        )

        col1, col2 = st.columns(2)
        with col1:
            to_name = st.text_input("👤 Recipient's name", placeholder="e.g. Priya")
        with col2:
            from_name = st.text_input("🙋 Your name", placeholder="e.g. Rohan")

        custom_title = st.text_input(
            "🏷️ Custom title (optional)",
            placeholder=f"e.g. Happy Birthday, {to_name or 'Priya'}!"
        )

        message = st.text_area(
            "💬 Your heartfelt message",
            placeholder="Write something beautiful from your heart...",
            height=150,
        )

        generate = st.button("🪄 Generate Wish Link")

    if generate:
        if not to_name.strip():
            st.warning("Please enter the recipient's name.")
            return
        if not from_name.strip():
            st.warning("Please enter your name.")
            return
        if not message.strip():
            st.warning("Please write a message.")
            return

        wish_data = {
            "type":  wish_type,
            "to":    to_name.strip(),
            "frm":   from_name.strip(),
            "title": custom_title.strip() or wish_type.split(" ", 1)[-1],
            "msg":   message.strip(),
        }
        token = encode_wish(wish_data)

        # Build link using current request info
        try:
            base_url = st.context.url.split("?")[0]
        except Exception:
            base_url = "http://localhost:8501"

        wish_url = f"{base_url}?wish={token}"

        st.markdown("---")
        st.success("🎉 Your wish link is ready! Copy and share it:")
        st.markdown(f'<div class="link-box">🔗 {wish_url}</div>', unsafe_allow_html=True)
        st.code(wish_url, language=None)

        st.markdown("#### 👀 Preview")
        meta  = WISH_TYPES.get(wish_type, WISH_TYPES["🎂 Birthday"])
        html  = build_wish_html(wish_data)
        st.components.v1.html(html, height=520, scrolling=False)

# ── VIEWER PAGE ───────────────────────────────────────────────────────────────

def viewer_page(token: str):
    wish = decode_wish(token)
    if wish is None:
        st.error("❌ This wish link is invalid or has been tampered with.")
        if st.button("🏠 Create your own wish"):
            st.query_params.clear()
            st.rerun()
        return

    html = build_wish_html(wish)
    st.components.v1.html(html, height=650, scrolling=False)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("💌 Create your own wish →"):
            st.query_params.clear()
            st.rerun()

# ── ROUTER ────────────────────────────────────────────────────────────────────

params = st.query_params
if "wish" in params:
    viewer_page(params["wish"])
else:
    creator_page()
