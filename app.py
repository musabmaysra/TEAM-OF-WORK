from flask import Flask, render_template, request, redirect, session
import os
import psycopg2


app = Flask(__name__)

app.secret_key = "TEAM_OF_WORK_SECRET_KEY"


def get_db_connection():
    conn = psycopg2.connect(os.environ.get("DATABASE_URL"))
    return conn



# إنشاء جدول workers إذا لم يكن موجوداً
conn = get_db_connection()
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS workers (
    id SERIAL PRIMARY KEY,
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
cursor.close()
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


        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO workers
        (fullname, national_id, address, rank, department, favorite_player, inspiration, phone)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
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
        cursor.close()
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
            print(username, password)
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


    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM workers ORDER BY id DESC")
    data = cursor.fetchall()

    cursor.close()
    conn.close()


    return render_template("workers.html", workers=data)
# حذف البيانات
@app.route("/delete/<int:id>")
def delete(id):

    if "admin" not in session:
        return redirect("/login")


    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM workers WHERE id=%s",
        (id,)
    )

    conn.commit()

    cursor.close()
    conn.close()


    return redirect("/workers")






# تعديل البيانات
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    if "admin" not in session:
        return redirect("/login")


    conn = get_db_connection()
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
        fullname=%s,
        national_id=%s,
        address=%s,
        rank=%s,
        department=%s,
        favorite_player=%s,
        inspiration=%s,
        phone=%s
        WHERE id=%s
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

        cursor.close()
        conn.close()


        return redirect("/workers")



    cursor.execute(
        "SELECT * FROM workers WHERE id=%s",
        (id,)
    )

    worker = cursor.fetchone()

    cursor.close()
    conn.close()


    return render_template("edit.html", worker=worker)






# تسجيل الخروج
@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect("/login")






# تشغيل التطبيق
if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )