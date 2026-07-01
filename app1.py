from flask import Flask, render_template_string, request, redirect, url_for, session
from app2 import validate_user, create_user
from app3 import main_bp
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.register_blueprint(main_bp)

LOGIN_HTML = """
<!doctype html>
<html dir="rtl">
<head>
<meta charset="utf-8">
<title>MZ-TK</title>
</head>
<body>
<h2>نظام MZ-TK</h2>

{% if error %}
<p style="color:red">{{ error }}</p>
{% endif %}

<form method="post">
    <input name="phone" placeholder="رقم الهاتف" required><br><br>
    <input type="password" name="password" placeholder="كلمة السر" required><br><br>
    <button type="submit">تسجيل</button>
</form>

<br>

<a href="/register">
    <button type="button">إنشاء حساب جديد</button>
</a>

</body>
</html>
"""

REGISTER_HTML = """
<!doctype html>
<html dir="rtl">
<head>
<meta charset="utf-8">
<title>إنشاء حساب</title>
</head>
<body>

<h2>إنشاء حساب جديد</h2>

{% if error %}
<p style="color:red">{{ error }}</p>
{% endif %}

<form method="post">

<input name="first_name" placeholder="الاسم الشخصي" required><br><br>
<input name="last_name" placeholder="اسم العائلة" required><br><br>
<input type="number" name="age" placeholder="العمر" required><br><br>
<input name="location" placeholder="مكان الإقامة" required><br><br>
<input name="cafe_name" placeholder="اسم المقهى" required><br><br>
<input name="cafe_map" placeholder="رابط موقع المقهى" required><br><br>
<input name="phone" placeholder="رقم الهاتف (212)" required><br><br>
<input type="email" name="email" placeholder="الإيميل" required><br><br>
<input type="password" name="password" placeholder="كلمة السر" required><br><br>
<input type="password" name="confirm_password" placeholder="تأكيد كلمة السر" required><br><br>
<input name="long_counter" placeholder="عداد طويلة" required><br><br>
<input name="business_name" placeholder="اسم النشاط التجاري" required><br><br>
<textarea name="desc" placeholder="الوصف"></textarea><br><br>

<button type="submit">تسجيل</button>

</form>

</body>
</html>
"""

SUCCESS_HTML = """
<!doctype html>
<html dir="rtl">
<head>
<meta charset="utf-8">
<title>تم التسجيل</title>
</head>
<body>

<h2>تم إنشاء حساب بنجاح</h2>
<h3>خطة مجانية لمدة 15 يوم</h3>

<a href="/">تسجيل الدخول</a>

</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        phone = request.form["phone"]
        password = request.form["password"]

        if validate_user(phone, password):
            session["phone"] = phone
            return redirect(url_for("main.dashboard"))

        return render_template_string(
            LOGIN_HTML,
            error="رقم الهاتف أو كلمة السر غير صحيحة"
        )

    return render_template_string(LOGIN_HTML)


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        data = request.form.to_dict()

        ok, msg = create_user(data)

        if ok:
            return render_template_string(SUCCESS_HTML)

        return render_template_string(
            REGISTER_HTML,
            error=msg
        )

    return render_template_string(REGISTER_HTML)


if __name__ == "__main__":
    app.run(debug=True, port=5000)