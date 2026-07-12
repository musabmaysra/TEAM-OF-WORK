from flask import Flask, render_template, request, redirect, session
import sqlite3


app = Flask(__name__)

app.secret_key = "TEAM_OF_WORK_SECRET_KEY"


# إنشاء قاعدة البيانات والجدول
conn = sqlite3.connect("TEAM_OF_WORK.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS workers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT,
    national_id TEXT,
    address TEXT,
    rank TEXT,
    department TEXT,
    favorite_player TEXT,
    inspiration TEXT,
    phone TEXT
)
""")

conn.commit()
conn.close()



# الصفحة الرئيسية وتسجيل البيانات
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        fullname = request.form["fullname"]
        national_id = request.form["national_id"]
        address = request.form["address"]
        rank = request.form["rank"]
        department = request.form["department"]
        favorite_player = request.form["favorite_player"]
        inspiration = request.form["inspiration"]
        phone = request.form["phone"]


        conn = sqlite3.connect("TEAM_OF_WORK.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO workers
        (fullname, national_id, address, rank, department, favorite_player, inspiration, phone)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            fullname,
            national_id,
            address,
            rank,
            department,
            favorite_player,
            inspiration,
            phone
        ))

        conn.commit()
        conn.close()

        print("تم حفظ البيانات بنجاح")


    return render_template("index.html")




# تسجيل دخول المشرف
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]


        if username == "admin" and password == "12345":

            session["admin"] = True

            return redirect("/workers")

        else:
            return "بيانات الدخول غير صحيحة"


    return render_template("login.html")





# عرض البيانات
@app.route("/workers")
def workers():

    if "admin" not in session:
        return redirect("/login")


    conn = sqlite3.connect("TEAM_OF_WORK.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM workers")
    data = cursor.fetchall()

    conn.close()


    return render_template("workers.html", workers=data)





# حذف البيانات
@app.route("/delete/<int:id>")
def delete(id):

    if "admin" not in session:
        return redirect("/login")


    conn = sqlite3.connect("TEAM_OF_WORK.db")
    cursor = conn.cursor()


    cursor.execute("DELETE FROM workers WHERE id=?", (id,))


    conn.commit()
    conn.close()


    return redirect("/workers")






# تعديل البيانات
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    if "admin" not in session:
        return redirect("/login")


    conn = sqlite3.connect("TEAM_OF_WORK.db")
    cursor = conn.cursor()


    if request.method == "POST":

        fullname = request.form["fullname"]
        national_id = request.form["national_id"]
        address = request.form["address"]
        rank = request.form["rank"]
        department = request.form["department"]
        favorite_player = request.form["favorite_player"]
        inspiration = request.form["inspiration"]
        phone = request.form["phone"]


        cursor.execute("""
        UPDATE workers SET
        fullname=?,
        national_id=?,
        address=?,
        rank=?,
        department=?,
        favorite_player=?,
        inspiration=?,
        phone=?
        WHERE id=?
        """,
        (
            fullname,
            national_id,
            address,
            rank,
            department,
            favorite_player,
            inspiration,
            phone,
            id
        ))


        conn.commit()
        conn.close()


        return redirect("/workers")



    cursor.execute("SELECT * FROM workers WHERE id=?", (id,))
    worker = cursor.fetchone()

    conn.close()


    return render_template("edit.html", worker=worker)





# تسجيل الخروج
@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect("/login")





# تشغيل البرنامج على الشبكة
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)