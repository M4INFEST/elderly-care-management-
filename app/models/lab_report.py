from app.extensions import db
from datetime import datetime


class LabReport(db.Model):
    __tablename__ = 'lab_reports'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    report_name = db.Column(db.String(100), nullable=False)
    report_type = db.Column(db.String(50), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='Normal')  # 'Normal', 'High', 'Review'
    file_size = db.Column(db.String(20), default='2.4 MB')

    def to_dict(self):
        return {
            'id': self.id,
            'report_name': self.report_name,
            'report_type': self.report_type,
            'date': self.date.strftime('%d %b %Y') if self.date else '',
            'status': self.status,
            'file_size': self.file_size
        }
