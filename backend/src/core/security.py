import hashlib
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _sha256_hash(password: str) -> str:
    """使用 SHA-256 对密码进行预哈希，解决 bcrypt 72 字节限制"""
    return hashlib.sha256(password.encode()).hexdigest()


def get_password_hash(password: str) -> str:
    """生成密码的哈希值（SHA-256 + bcrypt）"""
    sha256_password = _sha256_hash(password)
    # print(sha256_password,"\r\r\r")
    return pwd_context.hash(sha256_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码是否匹配（SHA-256 + bcrypt）"""
    sha256_password = _sha256_hash(plain_password)
    return pwd_context.verify(sha256_password, hashed_password)

