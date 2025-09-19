from flask import Flask,render_template,url_for,redirect,session,request,flash
from flask_sqlalchemy import SQLAlchemy
import base64


app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///test.db'
app.secret_key='SECRETE_KEY'


db =SQLAlchemy(app)


class User(db.Model):
    srno = db.Column(db.Integer,primary_key =True)
    username = db.Column(db.String,nullable =False)
    password = db.Column(db.String,nullable = False)
    images = db.Column(db.LargeBinary,nullable = True)


with app.app_context():
    db.create_all()





@app.route('/',methods=['GET','POST'])
def home():
    if request.method=='POST':
        username = request.form['username']
        password = request.form['password']
        img = request.files['img'].read()


        new_user = User(
            username = username,
            password = password,
            images =img
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Login Successful ✅ User added to DB", "success")


        return redirect(url_for('login'))
    return render_template('index.html')


@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username, password=password).first()

        if user:
            session['username'] = user.username # session is like key and value format {'username':'val','one':'two'}
            flash("Login Successful ✅", "success")
            return redirect(url_for('welcome'))
        else:
            flash("Invalid Username or Password ❌", "danger")
            return redirect(url_for('login'))
    return render_template('login.html')


@app.route('/update', methods=['GET', 'POST'])
def update():
    if request.method == 'POST':
        srno = request.form['srno']
        username = request.form['username']
        password = request.form['password']


        user = User.query.filter_by(srno=srno).first()

        if user:
            user.username = username
            user.password = password

            db.session.commit()  # no need for db.session.add(user)
            flash("User Updated Successfully ✅", "success")
            return redirect(url_for('login'))
        else:
            flash("User not found ❌", "danger")

    return render_template('update.html')


@app.route('/delete', methods=['GET', 'POST'])
def delete():
    if request.method == 'POST':
        srno = request.form['srno']

        user = User.query.get(srno)
        if not user:
            print(user)
            flash("User not found ❌", "danger")
        else:
            username = user.username
            print(user)
            db.session.delete(user)
            db.session.commit()
            flash(f"User '{username}' (srno={srno}) deleted successfully ✅", "success")
        return redirect(url_for('list'))

    return render_template('delete.html')



@app.route('/list', methods=['GET'])
def list():
        users= User.query.all()
        images = db.session.query(User).all()

        img_list = []

        if users:
            print(users)

            for i in images:
                img= base64.b64encode(i.images).decode('utf-8')
                img_list.append(img)

            return render_template('list.html',users=users,images= img_list)
        return render_template('list.html',users=users)



@app.route('/welcome')
def welcome():
    if 'username' not in session:
        flash("Please login first ❌", "warning")
        return redirect(url_for('login'))
    
    courses = [
        "Python Full Stack Developer",
        "Machine Learning Engineer",
        "Data Scientist",
        "AI Engineer"
    ]

    return render_template('welcome.html', username=session['username'], courses=courses)


@app.route('/course/<course_name>')
def course_page(course_name):
    return f"<h2>Course Page: {course_name}</h2><p>Course details coming soon 🚀</p>"


@app.route('/logout')
def logout():
    session.clear()   # remove all session data
    flash("Logged out successfully ✅", "success")
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)
