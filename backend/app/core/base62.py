ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(ALPHABET)

def encode_base62(num: int) -> str:
    if num <= 0:
        raise ValueError("ID must be a positive integer")

    chars = []
    while num > 0:
        num, rem = divmod(num, BASE)
        chars.append(ALPHABET[rem])

    return "".join(reversed(chars))

MAX_5_CHAR_ID = 62 ** 5 - 1  # 916,132,831

def encode_base62_fixed_5(id_: int) -> str:
    code = encode_base62(id_)
    if id_ <= MAX_5_CHAR_ID:
        return code.rjust(5, "0")
    return code  # overflow → grows naturally

SECRET_SALT = 0xA3F1C9  # keep this secret

def obfuscate_id(id_: int) -> int:
    return id_ ^ SECRET_SALT

def deobfuscate_id(obfuscated: int) -> int:
    return   obfuscated ^ SECRET_SALT

def generate_short_code(id_: int) -> str:
    obfuscated = obfuscate_id(id_)
    return encode_base62_fixed_5(obfuscated)




