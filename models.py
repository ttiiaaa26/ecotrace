from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    cafe_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    avatar_url = db.Column(db.String(512), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bins = db.relationship('SmartBin', backref='owner', lazy=True)
    pickups = db.relationship('PickupSchedule', backref='requester', lazy=True)
    notifications = db.relationship('Notification', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email}>'


class SmartBin(db.Model):
    __tablename__ = 'smart_bins'
    id = db.Column(db.Integer, primary_key=True)
    bin_id = db.Column(db.String(20), unique=True, nullable=False)  # e.g. BIN-001
    waste_type = db.Column(db.String(50), nullable=False)  # Organic, Plastic, etc.
    icon = db.Column(db.String(50), default='recycle')  # icon name
    capacity_percent = db.Column(db.Integer, default=0)  # 0-100
    status = db.Column(db.String(20), default='active')  # active, stable, offline, full_soon
    ai_enabled = db.Column(db.Boolean, default=True)
    location = db.Column(db.String(200), nullable=True)
    last_synced = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def status_label(self):
        if self.capacity_percent >= 90:
            return 'FULL SOON'
        if self.status == 'offline':
            return 'OFFLINE'
        if self.ai_enabled:
            return 'AI ACTIVE'
        return 'STABLE'

    def status_color(self):
        if self.capacity_percent >= 90:
            return 'danger'
        if self.status == 'offline':
            return 'offline'
        if self.ai_enabled:
            return 'ai'
        return 'stable'

    def bar_color(self):
        if self.capacity_percent >= 80:
            return '#EF4444'
        if self.capacity_percent >= 60:
            return '#F59E0B'
        return '#22C55E'


class PickupSchedule(db.Model):
    __tablename__ = 'pickup_schedules'
    id = db.Column(db.Integer, primary_key=True)
    pickup_time = db.Column(db.String(10), nullable=False)  # e.g. "09:00"
    pickup_date = db.Column(db.Date, nullable=False)
    team_name = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(20), default='menunggu')  # terjadwal, menunggu, selesai, dibatalkan
    bin_ids = db.Column(db.Text, nullable=True)  # comma-separated bin IDs
    notes = db.Column(db.Text, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def bin_list(self):
        if self.bin_ids:
            return [b.strip() for b in self.bin_ids.split(',')]
        return []

    def status_label(self):
        labels = {
            'terjadwal': 'TERJADWAL',
            'menunggu': 'MENUNGGU',
            'selesai': 'SELESAI',
            'dibatalkan': 'DIBATALKAN',
        }
        return labels.get(self.status, self.status.upper())


class WasteRecord(db.Model):
    __tablename__ = 'waste_records'
    id = db.Column(db.Integer, primary_key=True)
    record_date = db.Column(db.Date, nullable=False, default=date.today)
    organic_kg = db.Column(db.Float, default=0)
    plastic_kg = db.Column(db.Float, default=0)
    paper_kg = db.Column(db.Float, default=0)
    metal_kg = db.Column(db.Float, default=0)
    hazardous_kg = db.Column(db.Float, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    @property
    def total_kg(self):
        return self.organic_kg + self.plastic_kg + self.paper_kg + self.metal_kg + self.hazardous_kg


class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notif_type = db.Column(db.String(30), default='info')  # critical, jadwal, laporan, info
    is_read = db.Column(db.Boolean, default=False)
    action_url = db.Column(db.String(200), nullable=True)
    action_label = db.Column(db.String(80), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    def time_ago(self):
        delta = datetime.utcnow() - self.created_at
        minutes = int(delta.total_seconds() / 60)
        if minutes < 60:
            return f'{minutes} mnt yang lalu'
        hours = minutes // 60
        if hours < 24:
            return f'{hours} jam yang lalu'
        days = hours // 24
        return f'{days} hari yang lalu'

    def icon(self):
        icons = {
            'critical': 'bin-full',
            'jadwal': 'truck',
            'laporan': 'chart',
            'info': 'check',
        }
        return icons.get(self.notif_type, 'info')


def seed_demo_data():
    """Seed demo data if no users exist."""
    if User.query.count() > 0:
        return

    from datetime import timedelta, date

    # Demo user
    user = User(cafe_name="Café Kamu", email="demo@kafeanda.com")
    user.set_password("demo1234")
    db.session.add(user)
    db.session.flush()  # get user.id

    # Bins
    bins_data = [
        ('BIN-001', 'Organic Waste', 'leaf', 42, 'active', True),
        ('BIN-002', 'Plastic Bin', 'recycle', 92, 'active', False),
        ('BIN-003', 'Paper & Cardboard', 'file', 15, 'stable', False),
        ('BIN-004', 'Glass Disposal', 'glass', 68, 'active', True),
        ('BIN-005', 'Hazardous Materials', 'warning', 0, 'offline', False),
    ]
    for bin_id, wtype, icon, cap, status, ai in bins_data:
        b = SmartBin(
            bin_id=bin_id, waste_type=wtype, icon=icon,
            capacity_percent=cap, status=status, ai_enabled=ai,
            location='Kecamatan Kebayoran Baru, Jakarta',
            user_id=user.id
        )
        db.session.add(b)

    # Pickup schedules
    today = date.today()
    schedules = [
        ('09:00', today, 'Bank Sampah Hijau', 'Kecamatan Kebayoran Baru, Jakarta',
         'terjadwal', 'BIN-0012, BIN-0045'),
        ('14:30', today + timedelta(days=3), 'EcoRecycle Team', 'Jakarta Selatan',
         'menunggu', 'BIN-0099'),
    ]
    for time, dt, team, loc, status, bins in schedules:
        s = PickupSchedule(
            pickup_time=time, pickup_date=dt, team_name=team,
            location=loc, status=status, bin_ids=bins, user_id=user.id
        )
        db.session.add(s)

    # Waste records (last 7 days)
    for i in range(7):
        import random
        r = WasteRecord(
            record_date=today - timedelta(days=i),
            organic_kg=random.uniform(50, 120),
            plastic_kg=random.uniform(20, 60),
            paper_kg=random.uniform(10, 30),
            metal_kg=random.uniform(5, 20),
            user_id=user.id
        )
        db.session.add(r)

    # Notifications
    notifs = [
        ('Bin 03 is 90% full', 'Kapasitas hampir maksimal. Segera lakukan pengosongan untuk menjaga sanitasi lingkungan Café.', 'critical', '/bins', 'Request Pickup'),
        ('Pickup scheduled for tomorrow', 'Tim EcoTrace akan melakukan penjemputan rutin pada Selasa, 09:00 WIB. Pastikan akses bin tidak terhalang.', 'jadwal', '/schedule', None),
        ('Weekly report available', 'Ringkasan manajemen limbah minggu ini sudah siap. Efisiensi daur ulang Anda meningkat sebesar 12%!', 'laporan', '/analytics', 'Lihat Laporan'),
        ('Penjemputan Selesai', 'Limbah dari Bin 01 & 02 telah berhasil diangkut ke pusat pengelolaan EcoTrace.', 'info', None, None),
    ]
    for title, msg, ntype, url, alabel in notifs:
        n = Notification(
            title=title, message=msg, notif_type=ntype,
            action_url=url, action_label=alabel, user_id=user.id
        )
        db.session.add(n)

    db.session.commit()
    print("✅ Demo data seeded.")
