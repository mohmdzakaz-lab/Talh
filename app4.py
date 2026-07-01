from app3 import main_bp
from flask import render_template_string, request, session, redirect, url_for
import sqlite3, qrcode, io, base64

SETTINGS_HTML = '''
<h2>الإعدادات</h2>
<a href="{{url_for('main.profile')}}">ملف شخصي</a><br>
<a href="{{url_for('main.qr')}}">QR</a><br>
<a href="#">فعل اعلانات</a><br>
<a href="{{url_for('main.subscribe')}}">اشتراك</a><br>
<a href="{{url_for('main.logout')}}">خروج</a>
'''

PROFILE_HTML = '''
<h3>ملف شخصي</h3>
<form method="post">
{% for k,v in data.items() %}{{k}}: <input name="{{k}}" value="{{v}}"><br>{% endfor %}
<button>حفظ التغيرات</button>
</form>
'''

@main_bp.route("/settings")
def settings():
    if "phone" not in session: return redirect("/")
    return render_template_string(SETTINGS_HTML)

@main_bp.route("/profile", methods=["GET","POST"])
def profile():
    con = sqlite3.connect(DB)
    if request.method=="POST":
        con.execute("UPDATE users SET first_name=?,last_name=?,email=? WHERE phone=?",
                    (request.form["first_name"],request.form["last_name"],request.form["email"],session["phone"]))
        con.commit()
    data = con.execute("SELECT first_name,last_name,email,cafe_name FROM users WHERE phone=?", (session["phone"],)).fetchone()
    con.close()
    return render_template_string(PROFILE_HTML, data=dict(zip(["first_name","last_name","email","cafe_name"], data)))

@main_bp.route("/qr")
def qr():
    url = request.host_url + "order"
    img = qrcode.make(url)
    buf = io.BytesIO(); img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f'<h3>QR للمقهى</h3><img src="data:image/png;base64,{b64}"><br><a href="/dashboard">رجوع</a>'

@main_bp.route("/subscribe")
def subscribe(): return "<h3>خطة مجانية 15 يوم مفعلة</h3><a href='/settings'>رجوع</a>"

@main_bp.route("/logout")
def logout():
    session.clear(); return redirect("/")