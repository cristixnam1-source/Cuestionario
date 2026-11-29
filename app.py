import os, sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "cambia-esta-clave-antes-de-publicar")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "cambia123")
DB = os.environ.get("DB_PATH", "respuestas.db")

QUESTIONS = [
"¿Cuál es tu color favorito?","¿Cuál es tu comida favorita?","¿Cuál es tu postre favorito?",
"¿Qué bebida te encanta?","¿Cuál es tu animal o mascota favorita?","Si tuvieras una mascota, ¿qué nombre le pondrías?",
"¿Qué flores te gustan más?","¿Cuál es tu canción favorita en este momento?","¿Qué cantante o grupo te gusta mucho?",
"¿Qué película o serie podrías ver una y otra vez?","¿Qué tipo de ropa o estilo te encanta?","¿Qué perfume o aroma te gusta?",
"¿Qué dulce o snack nunca rechazarías?","¿Qué te gusta hacer cuando tienes tiempo libre?","¿Prefieres playa, campo, montaña o ciudad?",
"¿Qué lugar sueñas con conocer?","¿Qué regalo te haría ilusión recibir?","¿Hay algún regalo que siempre hayas querido pero nunca te dieron?",
"¿Prefieres regalos sorpresa o elegirlos tú?","¿Qué detalle sencillo te alegra el día?","¿Qué te hace reír muchísimo?",
"¿Qué cosas te molestan o te ponen de mal humor?","Cuando estás triste, ¿qué te ayuda a sentirte mejor?","¿Qué es algo que te da miedo?",
"¿Cuál es uno de tus sueños más grandes?","¿Qué te gustaría aprender o probar algún día?","¿Qué tipo de cita te parece más bonita?",
"¿Qué es lo que más valoras en una relación?","¿Qué te gustaría que yo hiciera más seguido por ti?","¿Hay algo más sobre ti que quisieras que supiera?"
]
def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS responses (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, answers TEXT)")
    return c
@app.route("/", methods=["GET","POST"])
def home():
    if request.method=="POST":
        import json
        answers=[request.form.get(str(i+1),"").strip() for i in range(len(QUESTIONS))]
        c=db(); c.execute("INSERT INTO responses(answers) VALUES (?)",(json.dumps(answers,ensure_ascii=False),)); c.commit(); c.close()
        return render_template("thanks.html")
    return render_template("index.html", questions=QUESTIONS)
@app.route("/admin", methods=["GET","POST"])
def admin():
    if request.method=="POST":
        if request.form.get("password")==ADMIN_PASSWORD:
            session["admin"]=True; return redirect(url_for("admin"))
        flash("Contraseña incorrecta.")
    if not session.get("admin"):
        return render_template("login.html")
    import json
    c=db(); rows=c.execute("SELECT * FROM responses ORDER BY id DESC").fetchall(); c.close()
    entries=[{"id":r["id"],"created":r["created_at"],"answers":json.loads(r["answers"])} for r in rows]
    return render_template("admin.html", entries=entries, questions=QUESTIONS)
@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("admin"))
if __name__=="__main__":
    app.run()
