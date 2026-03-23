from .database import db

class User(db.Model):
    __tablename__ = 'user' 
    id = db.Column(db.Integer(), primary_key=True)
    email = db.Column(db.String(), unique=True, nullable=False)
    password = db.Column(db.String(), nullable=False)
    type = db.Column(db.String(), default="user")
    address = db.Column(db.String(), nullable=False)
    pincode = db.Column(db.Integer(), nullable=False)
    reservations = db.relationship("Reserve_Parking_Spot", backref="user")

class Parking_Lot(db.Model):
    __tablename__ = 'parking_lot' 
    lot_id = db.Column(db.Integer(), primary_key=True)
    prime_location_name = db.Column(db.String(100), nullable=False)
    price_per_hour = db.Column(db.Integer(), nullable=False)
    address = db.Column(db.String(), nullable=False)
    max_spots = db.Column(db.Integer(), nullable=False)
    avalilabel=db.Column(db.Integer(),nullable=False)
    pincode = db.Column(db.Integer(), nullable=False)
    spots = db.relationship("Parking_Spot", backref="parking_lot") 
class Parking_Spot(db.Model):
    __tablename__ = 'parking_spot'  
    spot_id = db.Column(db.Integer(), primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey("parking_lot.lot_id"), nullable=False)  
    status = db.Column(db.String(1), default="A")
    reservations = db.relationship("Reserve_Parking_Spot", backref="parking_spot")  

class Reserve_Parking_Spot(db.Model):
    __tablename__ = 'reserve_parking_spot'  
    id = db.Column(db.Integer(), primary_key=True)
    spot_id = db.Column(db.Integer, db.ForeignKey("parking_spot.spot_id"), nullable=False) 
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime)
    unit_price = db.Column(db.Float, nullable=False)
    v_no=db.Column(db.String())
    address=db.Column(db.String())
    status=db.Column(db.String(),default="booked")
