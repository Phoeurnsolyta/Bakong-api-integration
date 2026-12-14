import hashlib


def generate_md5(qr_string: str) -> str:

    md5_hash = hashlib.md5(
        qr_string.encode("utf-8")
    ).hexdigest()

    return md5_hash
