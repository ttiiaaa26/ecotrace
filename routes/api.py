from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models import SmartBin, Notification
from app import db
import cloudinary.uploader

api_bp = Blueprint('api', __name__)


@api_bp.route('/bins', methods=['GET'])
@login_required
def get_bins():
    bins = SmartBin.query.filter_by(user_id=current_user.id).all()
    return jsonify([{
        'id': b.id,
        'bin_id': b.bin_id,
        'waste_type': b.waste_type,
        'capacity_percent': b.capacity_percent,
        'status': b.status,
        'ai_enabled': b.ai_enabled,
    } for b in bins])


@api_bp.route('/notifications/count', methods=['GET'])
@login_required
def notif_count():
    count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    return jsonify({'count': count})


@api_bp.route('/upload-avatar', methods=['POST'])
@login_required
def upload_avatar():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    allowed = {'image/jpeg', 'image/png', 'image/webp', 'image/gif'}
    if file.content_type not in allowed:
        return jsonify({'error': 'File type not allowed'}), 400

    try:
        result = cloudinary.uploader.upload(
            file,
            folder='ecotrace/avatars',
            public_id=f'user_{current_user.id}',
            overwrite=True,
            transformation=[
                {'width': 200, 'height': 200, 'crop': 'fill', 'gravity': 'face'}
            ]
        )
        current_user.avatar_url = result['secure_url']
        db.session.commit()
        return jsonify({'url': result['secure_url']})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
