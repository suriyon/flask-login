from flask import Flask, render_template, request, url_for, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String, Text, ForeignKey

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mydb.sqlite'
app.config['SECRET_KEY'] = b'dkfeidkkaid'

db = SQLAlchemy(app)

class User(db.Model):
  id: Mapped[int] = mapped_column(Integer, primary_key=True)
  username: Mapped[str] = mapped_column(String(25), nullable=False, unique=True)
  password: Mapped[str] = mapped_column(String(100), nullable=False)

  def set_password(self, password):
    self.password = generate_password_hash(password).encode('utf8')

  def check_password(self, password):
    return check_password_hash(self.password, password)

  def __repr__(self):
    return f'<User: {self.username}>'

@app.route("/")
def home():
  
  if 'username' in session:
    return redirect(url_for('dashboard'))
  
  return render_template('index.html', title='Home Page')

@app.route('/login', methods=['GET','POST'])
def login():
  if request.method == 'POST':
    username = request.form.get('username')
    password = request.form.get('password')
    # print(username)
    user = db.session.scalar(db.select(User).where(User.username==username))
    if user and user.check_password(password):
      session['username'] = username
      return redirect(url_for('dashboard'))
    

  return render_template('index.html', title='Login Page')

@app.route('/register', methods=['GET', 'POST'])
def register():
  if request.method == 'POST':
    username = request.form.get('username')
    password = request.form.get('password')
    print(username)
    user = db.session.scalar(db.select(User).where(User.username==username))
    if user:
      return render_template('index.html', title='User is already exists!')
    else:
      newUser = User(username=username, password=User.set_password(password))
      db.session.add(newUser)
      db.session.commit()
      session['username'] = username
      return redirect(url_for('dashboard'))

  return render_template('index.html', title='Register Form')
if __name__ == '__main__':
  with app.app_context():
    db.create_all()
  app.run(debug=True)