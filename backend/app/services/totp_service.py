import pyotp
import qrcode
from io import BytesIO
import base64
from app.core.config import settings


class TOTPService:
    @staticmethod
    def generate_secret() -> str:
        """Generate a random TOTP secret"""
        return pyotp.random_base32()

    @staticmethod
    def get_totp_uri(secret: str, email: str, issuer: str = None) -> str:
        """Generate TOTP URI for QR code"""
        if issuer is None:
            issuer = settings.TOTP_ISSUER
        totp = pyotp.TOTP(secret)
        return totp.provisioning_uri(name=email, issuer_name=issuer)

    @staticmethod
    def generate_qr_code(uri: str) -> str:
        """Generate QR code as base64 string"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(uri)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode()

    @staticmethod
    def verify_totp(secret: str, token: str) -> bool:
        """Verify TOTP token"""
        totp = pyotp.TOTP(secret)
        return totp.verify(token, valid_window=1)

    @staticmethod
    def generate_backup_codes(count: int = 10) -> list[str]:
        """Generate backup codes for 2FA recovery"""
        import secrets
        return [secrets.token_hex(4).upper() for _ in range(count)]

    @staticmethod
    def verify_backup_code(code: str, backup_codes: list[str]) -> tuple[bool, list[str]]:
        """Verify backup code and return remaining codes"""
        code = code.upper().replace("-", "")
        if code in backup_codes:
            remaining = [c for c in backup_codes if c != code]
            return True, remaining
        return False, backup_codes
