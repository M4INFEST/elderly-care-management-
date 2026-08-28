from app.extensions import db


class Geofence(db.Model):
    __tablename__ = 'geofences'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    zone_name = db.Column(db.String(100), default='Home Boundary')
    center_lat = db.Column(db.Float, default=13.0827)  # Chennai lat
    center_lng = db.Column(db.Float, default=80.2707)  # Chennai lng
    radius_meters = db.Column(db.Float, default=500.0)
    current_lat = db.Column(db.Float, default=13.0827)
    current_lng = db.Column(db.Float, default=80.2707)
    address = db.Column(db.String(200), default='Anna Nagar, Chennai, Tamil Nadu')
    is_inside = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'zone_name': self.zone_name,
            'address': self.address,
            'is_inside': self.is_inside,
            'current_location': {'lat': self.current_lat, 'lng': self.current_lng}
        }
