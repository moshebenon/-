import os, uuid
from datetime import datetime
import psycopg
from flask import Flask, request, session, redirect, render_template_string, abort
app=Flask(__name__)
app.secret_key=os.environ["SECRET_KEY"]
app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SECURE=True,SESSION_COOKIE_SAMESITE="Lax",PERMANENT_SESSION_LIFETIME=86400*31)
END=datetime.fromisoformat("2026-12-20T20:00:00+02:00")
CATS=[["טיקטוקר השנה",["אביתר עוזרי","עידן סנקר","תמר שאבי","נוסייר יאסין","אור זוטי","אנה זק","דניאל בראון","שחר לבנה","לרה גרינסס","Amit_trash","יובל ביטון","מוהנד טהא","דני זבולון","נטע ברזילי","עדי מרום","נועה קירל","אליזבת פטר","אלין כהן","מישה בסין","עומר לוי","שי בר","יובל שם טוב","שחר קדמי","כפיר אוחיון","שאדי ג׳אבר","אפרת אלמליח","נועה סול מתן","יעל כהן אריס","עידן בורוליה","קים אור אזולאי","Ran","יסמין עומרי","דילן דרור","אור רחמנוב","שיר שחר","שחר חיון","ג׳ינג׳ר","עידן שלווה","ג׳ואל","אורי נוביק","שירלי לוי","אורין ג׳ולי","לינוי פרידמן","כנרת שיק אוחנה","עדן אלל","Eliavu","דיאא עליאן","איאד זידאן","שף סאמר","סאהר מונתר"]],["זמר השנה",["עומר אדם","אייל גולן","אושר כהן","עדן חסון","פאר טסי","איתי לוי","ששון איפרם שאולוב","חנן בן ארי","ישי ריבו","נדב חנציס","נועם בתן","רואי אדם","אמיר דדון","אליעד נחום","שולי רנד"]],["זמרת השנה",["עדן בן זקן","אודיה","נועה קירל","אנה זק","שרית חדד","נסרין קדרי","נטע ברזילי","נרקיס","יובל דיין","ריטה","מירי מסיקה","שירי מימון","נועם קלינשטיין","מור רביעי","שירה זלוף"]],["סטרימר השנה",["רונן GG","עודד SVR","מיכאל IGZ","מאסטר אוהד","מאור המלך","Forceee","פדרו פדרר","SenseiFR","PsyQR","LiorsLife"]],["קונדיטורית השנה",["אור שפיץ","קרין גורן","עומר לוי","עדי מרום","קורל חוטה","הקונדיטורית אליה","נטלי לוין","קרן אגם","לין טלקר","נעמה גאון"]]]
def db():
    return psycopg.connect(os.environ["DATABASE_URL"],connect_timeout=8)
def init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS mb_media_2026_votes (voter uuid NOT NULL, category integer NOT NULL, candidate integer NOT NULL, PRIMARY KEY(voter,category))")
init()
@app.get("/")
def home():
    if "voter" not in session:
        session["voter"]=str(uuid.uuid4())
        session["csrf"]=str(uuid.uuid4())
        session.permanent=True
    with db() as c:
        counts={(a,b):n for a,b,n in c.execute("SELECT category,candidate,count(*) FROM mb_media_2026_votes GROUP BY category,candidate")}
        mine=dict(c.execute("SELECT category,candidate FROM mb_media_2026_votes WHERE voter=%s",(session["voter"],)))
    totals=[sum(counts.get((i,j),0) for j in range(len(names))) for i,(_,names) in enumerate(CATS)]
    return render_template_string(PAGE,cats=CATS,counts=counts,mine=mine,totals=totals,closed=datetime.now(END.tzinfo)>=END,csrf=session["csrf"])
@app.post("/vote")
def vote():
    if not session.get("voter") or not session.get("csrf") or request.form.get("csrf")!=session["csrf"]: abort(403)
    if datetime.now(END.tzinfo)>=END: return redirect("/")
    try:
        i=int(request.form["category"]); j=int(request.form["candidate"])
        if not 0<=i<len(CATS) or not 0<=j<len(CATS[i][1]): abort(400)
    except (ValueError,KeyError): abort(400)
    with db() as c:
        c.execute("INSERT INTO mb_media_2026_votes (voter,category,candidate) VALUES (%s,%s,%s) ON CONFLICT (voter,category) DO NOTHING",(session["voter"],i,j))
    return redirect("/")
@app.get("/health")
def health(): return "ok"
PAGE="""<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MB Media 2026</title><style>
*{box-sizing:border-box}body{margin:0;background:#101012;color:#f8f5ed;font:16px system-ui,sans-serif}main{max-width:850px;margin:auto;padding:18px}header{text-align:center;padding:35px 12px;background:radial-gradient(ellipse at top,#48391c,#141414 72%);border:1px solid #705b35;border-radius:24px}h1{color:#f0cd7e;font-size:clamp(36px,8vw,65px);margin:0}h2{color:#f0cd7e}p{line-height:1.6}.clock{font-size:25px;font-weight:bold;color:#f0cd7e;font-variant-numeric:tabular-nums}nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0}nav a,button{background:#e8c67b;color:#18130b;border:0;border-radius:12px;padding:10px 15px;text-decoration:none;font:inherit;font-weight:700}section{margin:22px 0;padding:16px;background:#1c1c20;border:1px solid #3e382b;border-radius:18px}.candidate{margin:10px 0;padding:12px;background:#27272b;border-radius:12px}.line{display:flex;justify-content:space-between;align-items:center;gap:10px}.meta{color:#c5c2bb;font-size:13px}.track{height:6px;background:#444;border-radius:10px;overflow:hidden;margin-top:9px}.fill{background:#e8c67b;height:100%}footer{color:#aaa;text-align:center;padding:20px}button:disabled{opacity:.6}a{color:#e8c67b}
section details>summary{cursor:pointer;color:#f0cd7e;font-weight:700;line-height:1.5;padding:4px 0;overflow-wrap:anywhere}section details[open]>summary{margin-bottom:8px}section:has(details:not([open])){padding:10px 12px;margin:8px 0}.choice{display:block;color:#c5c2bb;font-size:13px;font-weight:400;margin-top:3px} @media(max-width:600px){body{font-size:14px}main{padding:9px}header{padding:16px 9px;border-radius:16px}h1{font-size:clamp(25px,7vw,36px)}header h2{font-size:18px;margin:6px 0}header p{margin:7px 0;line-height:1.4}.clock{font-size:19px}nav{gap:5px;margin:12px 0}nav a{padding:7px 9px;font-size:12px}section{margin:10px 0;padding:10px;border-radius:12px}.candidate{margin:5px 0;padding:7px 9px;border-radius:9px}.candidate button{padding:7px 10px;font-size:13px;min-height:36px}.meta{font-size:12px}.track{height:4px;margin-top:5px}footer{padding:10px}}</style></head><body><main><header><h1 dir="ltr">MB Media 2026</h1><h2>🏆 נבחרי השנה של ישראל</h2><p>תבחרו קטגוריה ותצביעו למועמדים האהובים עליכם. הקול שלכם קובע!</p><div>הכרזת הזוכים · 20.12.2026 בשעה 20:00</div><p class="clock" id="clock"></p><p><a href="https://www.tiktok.com/@mb.media98" target="_blank" rel="noopener noreferrer">עקבו אחרינו בטיקטוק – MB Media</a></p><p><a href="https://wa.me/?text=%F0%9F%8F%86%20MB%20Media%202026%20%E2%80%93%20%D7%A0%D7%91%D7%97%D7%A8%D7%99%20%D7%94%D7%A9%D7%A0%D7%94%20%D7%A9%D7%9C%20%D7%99%D7%A9%D7%A8%D7%90%D7%9C!%20%D7%91%D7%97%D7%A8%D7%95%20%D7%A7%D7%98%D7%92%D7%95%D7%A8%D7%99%D7%94%20%D7%95%D7%94%D7%A6%D7%91%D7%99%D7%A2%D7%95%20%D7%9C%D7%9E%D7%95%D7%A2%D7%9E%D7%93%D7%99%D7%9D%20%D7%94%D7%90%D7%94%D7%95%D7%91%D7%99%D7%9D%20%D7%A2%D7%9C%D7%99%D7%9B%D7%9D.%20%D7%94%D7%A7%D7%95%D7%9C%20%D7%A9%D7%9C%D7%9B%D7%9D%20%D7%A7%D7%95%D7%91%D7%A2!%20https%3A%2F%2Fmb-media-2026-vuab.onrender.com" target="_blank" rel="noopener noreferrer" style="display:inline-block;background:#25D366;color:#102519;border-radius:12px;padding:12px 20px;font-weight:700;text-decoration:none">שתפו בוואטסאפ והזמינו חברים</a></p><p>5 קטגוריות · 100 מועמדים · {{totals|sum}} הצבעות</p></header><p class="meta">רשימת מועמדים ראשונית, בכפוף לאימות. ההצבעה מוגבלת לקול אחד בכל קטגוריה לכל דפדפן. אין אימות זהות, ולכן ההגבלה אינה חסינה מהצבעות כפולות. אין קשר רשמי למועמדים.</p>{% if not closed %}<p role="status">נותרו לך {{cats|length - mine|length}} מתוך {{cats|length}} קטגוריות להצבעה.</p>{% if mine|length == cats|length %}<p role="status">תודה! השלמת את כל ההצבעות. התוצאות הסופיות יוצגו כאן בסיום ההצבעה.</p>{% endif %}{% endif %}<nav>{% for title,names in cats %}{% if closed or loop.index0 not in mine %}<a href="#cat{{loop.index0}}">{{title}}</a>{% endif %}{% endfor %}</nav>
{% for title,names in cats %}{% set i=loop.index0 %}{% if closed or i not in mine %}<section id="cat{{i}}"><details {% if i not in mine %}open{% endif %}><summary>{{title}} · {{totals[i]}} קולות{% if i in mine %}<span class="choice">✓ הצבעת ל: {{names[mine[i]]}} · לחצו להצגת התוצאות</span>{% endif %}</summary>{% set peak=namespace(n=0) %}{% for name in names %}{% set n=counts.get((i,loop.index0),0) %}{% if n>peak.n %}{% set peak.n=n %}{% endif %}{% endfor %}
{% for name in names %}{% set j=loop.index0 %}{% set n=counts.get((i,j),0) %}{% set percent=(100*n/totals[i])|round(1) if totals[i] else 0 %}<div class="candidate"><div class="line"><div><strong>{{name}}</strong>{% if n and n==peak.n %} <span class="meta">{{'מוביל/ה בתוצאות הסופיות' if closed else 'מוביל/ה'}}</span>{% endif %}<div class="meta">{{n}} קולות · {{percent}}%</div></div>{% if not closed %}<form method="post" action="/vote"><input type="hidden" name="category" value="{{i}}"><input type="hidden" name="candidate" value="{{j}}"><input type="hidden" name="csrf" value="{{csrf}}"><button {% if i in mine %}disabled{% endif %}>{{'נבחר' if mine.get(i)==j else ('הצבעת' if i in mine else 'הצבעה')}}</button></form>{% endif %}</div><div class="track"><div class="fill" style="width:{{percent}}%"></div></div></div>{% endfor %}</details></section>{% endif %}{% endfor %}<footer>MB Media 2026 · הצבעת קהל · <a href="/">רענון תוצאות</a></footer></main><script>
document.querySelectorAll("nav a").forEach(a=>a.addEventListener("click",()=>{const d=document.querySelector(a.getAttribute("href")+" details");if(d)d.open=true;}));
function tick(){let t=Math.max(0,Math.floor((Date.parse('2026-12-20T20:00:00+02:00')-Date.now())/1000));document.getElementById('clock').textContent=t?Math.floor(t/86400)+' ימים · '+String(Math.floor(t/3600)%24).padStart(2,'0')+':'+String(Math.floor(t/60)%60).padStart(2,'0')+':'+String(t%60).padStart(2,'0'):'ההצבעה הסתיימה';}tick();setInterval(tick,1000);
</script></body></html>"""
