from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import SmartBin, Notification
from app import db
from datetime import datetime

bins_bp = Blueprint('bins', __name__)


@bins_bp.route('/bins')
@login_required
def list_bins():
    bins = SmartBin.query.filter_by(user_id=current_user.id).order_by(SmartBin.bin_id).all()
    return render_template('bins.html', bins=bins)


@bins_bp.route('/bins/register', methods=['POST'])
@login_required
def register_bin():
    bin_id = request.form.get('bin_id', '').strip().upper()
    waste_type = request.form.get('waste_type', '').strip()
    location = request.form.get('location', '').strip()
    ai_enabled = request.form.get('ai_enabled') == 'on'

    if not bin_id or not waste_type:
        flash('Bin ID dan tipe sampah wajib diisi.', 'error')
        return redirect(url_for('bins.list_bins'))

    if SmartBin.query.filter_by(bin_id=bin_id).first():
        flash(f'Bin ID {bin_id} sudah terdaftar.', 'error')
        return redirect(url_for('bins.list_bins'))

    icon_map = {
        'Organic Waste': 'leaf',
        'Plastic Bin': 'recycle',
        'Paper & Cardboard': 'file',
        'Glass Disposal': 'glass',
        'Hazardous Materials': 'warning',
        'General Waste': 'trash',
    }

    new_bin = SmartBin(
        bin_id=bin_id,
        waste_type=waste_type,
        icon=icon_map.get(waste_type, 'trash'),
        capacity_percent=0,
        status='active',
        ai_enabled=ai_enabled,
        location=location,
        user_id=current_user.id
    )
    db.session.add(new_bin)

    # Add notification
    notif = Notification(
        title=f'Bin {bin_id} berhasil didaftarkan',
        message=f'Smart bin baru ({waste_type}) telah terhubung ke sistem EcoTrace.',
        notif_type='info',
        user_id=current_user.id
    )
    db.session.add(notif)
    db.session.commit()

    flash(f'Bin {bin_id} berhasil didaftarkan! 🎉', 'success')
    return redirect(url_for('bins.list_bins'))


@bins_bp.route('/bins/<int:bin_db_id>/update', methods=['POST'])
@login_required
def update_bin(bin_db_id):
    bin_obj = SmartBin.query.filter_by(id=bin_db_id, user_id=current_user.id).first_or_404()
    capacity = request.form.get('capacity_percent', type=int)
    status = request.form.get('status')

    if capacity is not None:
        bin_obj.capacity_percent = max(0, min(100, capacity))
    if status:
        bin_obj.status = status
    bin_obj.last_synced = datetime.utcnow()
    db.session.commit()

    flash(f'Data {bin_obj.bin_id} diperbarui.', 'success')
    return redirect(url_for('bins.list_bins'))


@bins_bp.route('/bins/<int:bin_db_id>/empty', methods=['POST'])
@login_required
def empty_bin(bin_db_id):
    bin_obj = SmartBin.query.filter_by(id=bin_db_id, user_id=current_user.id).first_or_404()
    bin_obj.capacity_percent = 0
    bin_obj.last_synced = datetime.utcnow()
    db.session.commit()
    flash(f'{bin_obj.bin_id} berhasil dikosongkan.', 'success')
    return redirect(url_for('dashboard.home'))
