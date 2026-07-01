from flask import Blueprint, render_template_string, request, redirect, url_for, session
import sqlite3

main_bp = Blueprint("main", __name__)
DB = "mz_tk.db"

DASH_HTML = '''
<!doctype html><html dir="rtl"><head><meta charset="utf-8"><title>لوحة MZ-TK</title>
<style>body{font-family:Tahoma;margin:20px}.card{border:1px solid #ccc;padding:10px;margin:5px}</style></head>
<body>
<div style="display:flex;justify-content:space-between">
  <h2>نظام MZ-TK</h2>
  <a href="{{url_for('main.settings')}}">⚙️ الإعدادات</a>
</div>
<div class="card">
  <b>إحصائيات اليوم</b> زبون: {{count}} | ربح: {{profit}} درهم <br>
  <b>فرق البارح</b> +12%
</div>
<h3>الطلبات الحية</h3>
{% for o in orders %}
<div class="card">
  طاولة {{o[1]}} - {{o[2]}} - {{o[3]}}
  <a href="{{url_for('main.confirm',oid=o[0])}}">✅</a>
  <a href="{{url_for('main.delete',oid=o[0])}}">❌</a>
</div>
{% endfor %}

<h3>المنيو +40 مشروب</h3>
{% for m in menu %}
<div>{{m[1]}} - {{m[2]}} درهم
  <a href="{{url_for('main.del_item',mid=m[0])}}">حذف</a>
  <a href="{{url_for('main.edit_item',mid=m[0])}}">تغير</a>
</div>
{% endfor %}
<a href="{{url_for('main.publish')}}"><button>زر النشر</button></a>
<a href="{{url_for('main.settings')}}"><button>ملف شخصي</button></a>
</body></html>
'''

@main_bp.route("/dashboard")
def dashboard():
    if "phone" not in session: return redirect("/")
    con = sqlite3.connect(DB)
    orders = con.execute("SELECT * FROM orders WHERE status='pending'").fetchall()
    menu = con.execute("SELECT * FROM menu").fetchall()
    count = con.execute("SELECT COUNT(*) FROM orders WHERE status='done'").fetchone()[0]
    profit = con.execute("SELECT SUM(m.price) FROM orders o JOIN menu m ON o.item=m.name WHERE o.status='done'").fetchone()[0] or 0
    con.close()
    return render_template_string(DASH_HTML, orders=orders, menu=menu, count=count, profit=profit)

@main_bp.route("/confirm/<int:oid>")
def confirm(oid):
    con = sqlite3.connect(DB); con.execute("UPDATE orders SET status='done' WHERE id=?", (oid,)); con.commit(); con.close()
    return redirect(url_for("main.dashboard"))

@main_bp.route("/delete/<int:oid>")
def delete(oid):
    con = sqlite3.connect(DB); con.execute("DELETE FROM orders WHERE id=?", (oid,)); con.commit(); con.close()
    return redirect(url_for("main.dashboard"))

@main_bp.route("/del_item/<int:mid>")
def del_item(mid):
    con = sqlite3.connect(DB); con.execute("DELETE FROM menu WHERE id=?", (mid,)); con.commit(); con.close()
    return redirect(url_for("main.dashboard"))

@main_bp.route("/edit_item/<int:mid>", methods=["GET","POST"])
def edit_item(mid):
    if request.method=="POST":
        con = sqlite3.connect(DB); con.execute("UPDATE menu SET name=?,price=? WHERE id=?", (request.form["n"],request.form["p"],mid)); con.commit(); con.close()
        return redirect(url_for("main.dashboard"))
    return '''<form method="post">اسم: <input name="n"><br>ثمن: <input name="p"><button>حفظ</button></form>'''

@main_bp.route("/publish")
def publish(): return "<h3>تم النشر</h3><a href='/dashboard'>رجوع</a>"