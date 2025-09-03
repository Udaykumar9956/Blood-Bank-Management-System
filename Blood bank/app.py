from flask import *
import firebase_admin
from firebase_admin import db,credentials

cred = credentials.Certificate(r"C:\Users\91778\Desktop\Blood bank ff\Blood bank\firebase-auth.json")
firebase_admin.initialize_app(cred,{"databaseURL" : "https://bloodbank-42b1c-default-rtdb.asia-southeast1.firebasedatabase.app/"})
ref = db.reference('/')
app = Flask(__name__) 

@app.route('/') 
def login():
    return render_template('login.html')
@app.route('/register',methods=['GET','POST']) 
def register():
    return render_template('register.html')

@app.route('/checkuser', methods=['GET', 'POST'])
def check():
    error=None 
    try:
        username = request.form['username']
        password = request.form['password'] 

        user_info_ref = db.reference(f'user/{username}')
        user_info = user_info_ref.get()

        if user_info and user_info['password'] == password:
            return render_template('home_page.html')
        else:
            error = "Invalid username or password"
    except Exception as e:
        error = f"An error occurred: {e}"
    return render_template('login.html',error=error)
@app.route('/newuser', methods=['GET', 'POST'])
def newuser():
        try:
            username = request.form['username']
            email = request.form['email']
            phone_number = request.form['phone']
            password = request.form['password']

            user_ref = db.reference(f'user/{username}')
            user_ref.set({
                'username': username, 
                'email': email,
                'phone': phone_number,
                'password': password 
            })

            return redirect('/')
        except Exception as e: 
            print("Registration Error:", e)
            return "Something went wrong: " + str(e)


@app.route('/homepage',methods=['GET','POST']) 
def homepage():
    return render_template('home_page.html') 

@app.route('/add_donar',methods=['GET','POST']) 
def add_donar(): 
    return render_template('Add_Donsar.html')

@app.route('/finddonar',methods=['GET','POST']) 
def finddonar(): 
    return render_template('find_donar.html')



@app.route('/insertdonor', methods=['POST'])
def insertdonar():
    message="✅ Donor added successfully!"
    username = request.form.get('donorName')
    user_ref = db.reference(f'donors/{username}') 
    user_ref.set({ 
            "name": request.form.get('donorName'),
            "gender": request.form.get('Gender'),
            "blood_type": request.form.get('bloodType'), 
            "phone_number": request.form.get('phoneNumber'),
            "email": request.form.get('Email'),  
            "primary_location": request.form.get('pLocation'),
            "secondary_location": request.form.get('sLocation')
        })
    return render_template('Add_Donsar.html') 

@app.route('/displaydonor',methods=['POST'])
def displaydonor():
    bloodtype = request.form.get('bloodtype', '').strip().lower()
    location = request.form.get('location', '').strip().lower()

    # Validate input
    if not bloodtype or not location:
        return "⚠ Blood type and location are required.", 400

    try:
        # Fetch all donors
        ref = db.reference('donors')
        all_donors = ref.get()

        matching_donors = {}

        for key, donor in (all_donors or {}).items():
            donor_blood = donor.get("blood_type", "").strip().lower()
            primary_location = donor.get("primary_location", "").strip().lower()
            secondary_location = donor.get("secondary_location", "").strip().lower()

            if donor_blood == bloodtype and location in [primary_location, secondary_location]:
                matching_donors[key] = donor
        return render_template('find_donar.html', donors=matching_donors)

    except Exception as e:

        print("Error in displaydonor:", str(e))
        return "❌ Error retrieving donor data.", 500
@app.route('/listofall',methods=['GET'])
def listofall():
    try:
        ref=db.reference('donors')
        all_donors = ref.get() or {}
        return render_template('listofall.html', donors=all_donors)
    except Exception as e:

        print("Error fetching all donors:", e)

        return "Error retrieving donor data.", 500


if __name__ == '__main__':  
    app.run(debug=True)