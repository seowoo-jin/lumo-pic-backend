import uuid
from io import BytesIO

import boto3
from botocore.config import Config as BotoConfig
from PIL import Image
from flask import current_app


def get_s3_client():
    region = current_app.config.get('AWS_REGION', 'ap-northeast-2')
    return boto3.client(
        's3',
        region_name=region,
        endpoint_url=f'https://s3.{region}.amazonaws.com',
        config=BotoConfig(s3={'addressing_style': 'virtual'}),
    )


def generate_presigned_upload_url(filename):
    """Generate a presigned PUT URL for direct S3 upload."""
    s3 = get_s3_client()
    bucket = current_app.config['S3_BUCKET']
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'jpg'
    s3_key = f"photos/{uuid.uuid4().hex}.{ext}"

    content_type_map = {
        'jpg': 'image/jpeg', 'jpeg': 'image/jpeg',
        'png': 'image/png', 'gif': 'image/gif', 'webp': 'image/webp',
    }
    content_type = content_type_map.get(ext, 'image/jpeg')

    url = s3.generate_presigned_url(
        'put_object',
        Params={'Bucket': bucket, 'Key': s3_key, 'ContentType': content_type},
        ExpiresIn=600,
    )
    return url, s3_key, content_type


def generate_thumbnail(s3_key):
    """Download original from S3, create thumbnail, upload back."""
    s3 = get_s3_client()
    bucket = current_app.config['S3_BUCKET']

    response = s3.get_object(Bucket=bucket, Key=s3_key)
    img_bytes = response['Body'].read()

    img = Image.open(BytesIO(img_bytes))
    img.thumbnail((400, 400))

    fmt = 'JPEG'
    if s3_key.lower().endswith('.png'):
        fmt = 'PNG'
    elif s3_key.lower().endswith('.webp'):
        fmt = 'WEBP'

    thumb_buffer = BytesIO()
    img.save(thumb_buffer, format=fmt, quality=80)
    thumb_buffer.seek(0)

    thumb_key = s3_key.replace('photos/', 'thumbnails/', 1)
    s3.put_object(
        Bucket=bucket,
        Key=thumb_key,
        Body=thumb_buffer,
        ContentType=f'image/{fmt.lower()}',
    )
    return thumb_key


def get_presigned_url(s3_key, expires_in=3600):
    """Generate a presigned GET URL for an S3 object."""
    if not s3_key:
        return None
    s3 = get_s3_client()
    bucket = current_app.config['S3_BUCKET']
    return s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': bucket, 'Key': s3_key},
        ExpiresIn=expires_in,
    )


def extract_exif_from_s3(s3_key):
    """Download image from S3 and extract EXIF data."""
    s3 = get_s3_client()
    bucket = current_app.config['S3_BUCKET']

    response = s3.get_object(Bucket=bucket, Key=s3_key)
    img_bytes = response['Body'].read()

    exif_info = {}
    try:
        img = Image.open(BytesIO(img_bytes))
        exif_info['file_size'] = len(img_bytes)
        exif_info['width'] = img.width
        exif_info['height'] = img.height

        exif_raw = img.getexif()
        if exif_raw:
            TAG_MAP = {
                271: 'camera_make', 272: 'camera_model',
                37386: 'focal_length', 33437: 'aperture',
                33434: 'shutter_speed', 34855: 'iso',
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
