from flask import Flask,render_template,redirect,request
from flask import current_app as app
from datetime import datetime
import random

from .models import *

@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form["email"]
        password=request.form['password']
        this_user=User.query.filter_by(email=email).first()
        if this_user:
            if password==this_user.password:
                if this_user.type=="admin":
                    return redirect('/admin')
                else:
                    return redirect(f'/user_dashboard/{int(this_user.id)}')
            else:
                return 'check your pasword'
        else:
            return 'user not found '
    return render_template('login.html')
@app.route('/register',methods=['GET','POST'])
def reg():
    if request.method=='POST':
        email=request.form["email"]
        password=request.form['password']
        address=request.form['address']
        pincode=request.form['pincode']
        # password=request.form['password']
        this_user=User.query.filter_by(email=email).first()
        if this_user:
            return " user already exist"
        else:
            user=User(email=email, password=password,address=address,pincode=pincode)
            db.session.add(user)
            db.session.commit()
            return redirect('/login')
    return render_template('reg.html')

@app.route('/admin',methods=["GET","POST"])
def admin():
    lot = Parking_Lot.query.all()
    spot=Parking_Spot.query.all()
    return render_template('admin_dashboard.html',spot=spot,lot=lot)

@app.route('/add_prking_lot',methods=["GET","POST"])
def add_parking_lot():
    if request.method=="POST":
        prime_location_name=request.form["prime_location_name"]
        price_per_hour=request.form['price_per_hour']
        address=request.form['address']
        pincode=request.form['pincode']
        max_spots=request.form['max_spots']
        u=Parking_Lot(prime_location_name=prime_location_name, price_per_hour=price_per_hour,address=address,max_spots=max_spots,avalilabel=max_spots,pincode=pincode)
        db.session.add(u)
        db.session.commit()
        for _ in range(int(max_spots)):
            p_spot = Parking_Spot(lot_id=u.lot_id)
            db.session.add(p_spot)
        db.session.commit()
        return redirect('/admin')
    return render_template('add_parking_lot.html')


@app.route('/edit_parking_lot/<int:id>',methods=["GET","POST"])
def edit_parking_lot(id):
    lot=Parking_Lot.query.get_or_404(id)
    if request.method=="POST":
        lot.prime_location_name=request.form["prime_location_name"]
        lot.price_per_hour=request.form['price_per_hour']
        lot.address=request.form['address']
        lot.pincode=request.form['pincode']
        

        new_max_spots=int(request.form['max_spots'])
        spots = Parking_Spot.query.filter_by(lot_id=lot.lot_id).all()
        total_spots = len(spots)
        occupied_spots = [spot for spot in spots if spot.status=='O']
        occupied_count = len(occupied_spots)
        if new_max_spots > occupied_count:
            if new_max_spots > total_spots:
                for _ in range(new_max_spots - total_spots):
                    db.session.add(Parking_Spot(lot_id=lot.lot_id))
            elif new_max_spots < total_spots:
                unoccupied_spots = [spot for spot in spots if not spot.status=='O']
                spots_to_remove = total_spots - new_max_spots
                for spot in unoccupied_spots[:spots_to_remove]:
                    db.session.delete(spot)
            lot.max_spots=request.form['max_spots']
        db.session.commit()
        return redirect('/admin')
    return render_template("edit_parking_lot.html",spot=lot)

@app.route("/delete/<int:id>")
def delete(id):
    lot=Parking_Lot.query.get_or_404(id)
    print(lot)
    spot=Parking_Spot.query.filter_by(lot_id=lot.lot_id).all()
    print("this is spot: ",spot)
    for i in spot:
        if i.status=='O':
            return redirect("/admin")
        reserve=Reserve_Parking_Spot.query.filter_by(spot_id=i.spot_id).all()
        if reserve:
            for j in reserve:
                db.session.delete(j)
        db.session.delete(i)

    db.session.delete(lot)
    db.session.commit()
    return redirect("/admin")

@app.route("/view_parking_spot/<int:id>",methods=["GET",'POST'])
def view_spot(id):
    spot=Parking_Spot.query.filter_by(spot_id=id).first()
    if request.method=="POST":
        spot=Parking_Spot.query.get_or_404(spot.spot_id)
        lot=spot.parking_lot
        db.session.delete(spot)
        lot.avalilabel-=1
        lot.max_spots-=1
        db.session.commit()
        return redirect('/admin')
    return render_template('view_spot.html',spot=spot)

@app.route("/status_details/<int:id>",methods=['GET','POST'])
def status_details(id):
    spot=Reserve_Parking_Spot.query.filter_by(spot_id=id).first()
    main_spot=spot.parking_spot
    lot=main_spot.parking_lot
    now = datetime.now()
    time_difference = now - spot.start_time
    time_difference=time_difference.total_seconds() / 3600
    price=time_difference*lot.price_per_hour
    if request.method=="POST":
        return redirect(f'/view_parking_spot/{spot.spot_id}')
    return render_template("status_details.html", spot=spot,price=price)



@app.route("/all_users")
def all_users():
    return render_template('user.html',user=User.query.filter(User.type=='user').all())

@app.route('/user_dashboard/<int:id>',methods=['GET','POST'])
def user(id):
    this_user = User.query.filter_by(id=id).first()
    result=None
    key=None
    if request.method=="POST":
        key=request.form["key"]
        result=Parking_Lot.query.filter(Parking_Lot.address.contains(key)).all()
    return render_template("user_dashboard.html",this_user=this_user,result=result,key=key)



@app.route('/book/<int:id>/<int:l_id>', methods=['GET', 'POST'])

def book(id,l_id):
    this_user = User.query.filter_by(id=id).first()
    lot=Parking_Lot.query.get_or_404(l_id)
    if request.method == "GET":
        spot = Parking_Spot.query.filter_by(lot_id=lot.lot_id, status="A").all()
        spot = random.choice(spot)
        return render_template('book.html', this_user=this_user, lot=lot, spot=spot, l_id=l_id)
    
    if request.method=="POST":
        spot_id = request.form.get("spot_id")
        spot = Parking_Spot.query.get_or_404(spot_id)
        history=Reserve_Parking_Spot.query.filter_by(spot_id=spot.spot_id).first()
        dt = datetime.now()

        timestamp = int(dt.timestamp())
        dt = datetime.fromtimestamp(timestamp)
        address=lot.address
        v_no=request.form["v_no"]
        if not history:
            reserve=Reserve_Parking_Spot(spot_id=spot.spot_id,user_id=this_user.id,start_time=dt,unit_price=lot.price_per_hour,v_no=v_no,address=address)
            db.session.add(reserve)
        else:
            history.start_time=dt
            history.end_time=None
            history.v_no=v_no
            history.status="booked"
        
        
        spot.status="O"
        lot.avalilabel-=1
        db.session.commit()
        return redirect(f'/user_dashboard/{this_user.id}')


@app.route('/release/<int:u_id>/<int:id>',methods=["GET","POST"])
def release( u_id,id ):
    this_user = User.query.filter_by(id=u_id).first()
    history=Reserve_Parking_Spot.query.filter_by(id=id,user_id=this_user.id).first()
    spot=history.parking_spot
    lot=spot.parking_lot
    now = datetime.now()
    time=int(now.timestamp())
    dt = datetime.fromtimestamp(time)
    time_difference = now - history.start_time
    time_difference=time_difference.total_seconds() / 3600
    price=time_difference*lot.price_per_hour
    if request.method=="POST":
        history.end_time=dt
        history.status="release"
        spot.status="A"
        lot.avalilabel+=1
        db.session.commit()
        return redirect(f'/user_dashboard/{this_user.id}')
    return render_template('release.html',this_user=this_user,history=history,cost=price,end_time=now)























@app.route('/summery')
def summery():
    return render_template('summery.html')


# @app.route('/view_delete')
# def view_delete():
#     return render_template("view_delete.html")













