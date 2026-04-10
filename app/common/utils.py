import os
import uuid
from werkzeug.utils import secure_filename
from PIL import Image
from app.common.constants import ALLOWED_IMAGE_EXTENSIONS


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS


def generate_unique_filename(original_filename):
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'jpg'
    return f"{uuid.uuid4().hex}.{ext}"


def save_uploaded_image(file, upload_folder):
    if not file or not file.filename:
        return None, None

    filename = secure_filename(file.filename)
    if not allowed_file(filename):
        return None, None

    unique_name = generate_unique_filename(filename)
    os.makedirs(upload_folder, exist_ok=True)

    filepath = os.path.join(upload_folder, unique_name)
    file.save(filepath)

    # Generate thumbnail
    thumb_name = f"thumb_{unique_name}"
    thumb_path = os.path.join(upload_folder, thumb_name)
    try:
        img = Image.open(filepath)
        img.thumbnail((300, 300))
        img.save(thumb_path)
    except Exception:
        thumb_name = unique_name

    photo_url = f"/uploads/{unique_name}"
    thumbnail_url = f"/uploads/{thumb_name}"

    return photo_url, thumbnail_url


def extract_exif_data(filepath):
    exif_info = {}
    try:
        img = Image.open(filepath)
        file_size = os.path.getsize(filepath)
        exif_info['file_size'] = file_size
        exif_info['width'] = img.width
        exif_info['height'] = img.height

        exif_raw = img.getexif()
        if not exif_raw:
            return exif_info

        # EXIF tag IDs
        TAG_MAP = {
            271: 'camera_make',
            272: 'camera_model',
            37386: 'focal_length',
            33437: 'aperture',
            33434: 'shutter_speed',
            34855: 'iso',
        }

        for tag_id, field_name in TAG_MAP.items():
            value = exif_raw.get(tag_id)
            if value is not None:
                if hasattr(value, 'numerator'):
                    exif_info[field_name] = float(value)
                else:
                    exif_info[field_name] = str(value)

    except Exception:
        pass

    return exif_info


def mask_email(email):
    if not email or '@' not in email:
        return '***'
    local, domain = email.split('@', 1)
    if len(local) <= 2:
        masked_local = '*' * len(local)
    else:
        masked_local = local[0] + '*' * (len(local) - 2) + local[-1]
    return f"{masked_local}@{domain}"


def paginate_query(query, page, per_page):
    from app.common.constants import PAGINATION_MAX_PER_PAGE
    per_page = min(per_page, PAGINATION_MAX_PER_PAGE)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        'items': pagination.items,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages,
    }
