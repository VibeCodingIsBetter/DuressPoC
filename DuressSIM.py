import os
import hashlib
import secrets
import string
import time

# Файлы основного (реального) профиля
MAIN_ENC_FILENAME = "vault_main.zero"
MAIN_KEYSLOT = "keyslot_main.bin"

# Файлы отвлекающего (duress) профиля (используются только в режиме "Умно")
DECOY_ENC_FILENAME = "vault_decoy.zero"
DECOY_KEYSLOT = "keyslot_decoy.bin"

# Системный реестр профилей (имитация метаданных ОС)
USERLIST_META = "system_userlist.meta"

KEY_SIZE = 32  # 256 бит


def derive_key(pin: str) -> bytes:
    """Получает 32-байтовый ключ (KEK) из PIN-кода."""
    return hashlib.sha256(pin.encode("utf-8")).digest()


def xor_cipher(data: bytes, key: bytes) -> bytes:
    """Шифрует и расшифровывает данные методом XOR с расширением ключевого потока."""
    out = bytearray()
    block_index = 0
    pos = 0

    while pos < len(data):
        keystream = hashlib.sha256(key + block_index.to_bytes(4, "big")).digest()
        chunk = data[pos : pos + len(keystream)]
        for b, k in zip(chunk, keystream):
            out.append(b ^ k)
        pos += len(chunk)
        block_index += 1

    return bytes(out)


def get_valid_pin(prompt_text: str) -> str:
    while True:
        pin = input(prompt_text).strip()
        if 1 <= len(pin) <= 4:
            return pin
        print("[!] Ошибка: PIN должен содержать от 1 до 4 символов.")


def choose_duress_mode() -> str:
    """Выбор стратегии срабатывания Duress PIN перед настройкой."""
    print("=== Выбор режима работы Duress PIN ===")
    print("  [1] Умно   — тихий переход в отвлекающий профиль + фоновое сжигание основного ключа")
    print("  [2] Громко — мгновенное сжигание всех ключей и перезагрузка к заводскому экрану (как в GrapheneOS)")

    while True:
        choice = input("Выберите режим (1 или 2): ").strip()
        if choice == "1":
            return "smart"
        if choice == "2":
            return "loud"
        print("[!] Введите '1' (Умно) или '2' (Громко).")


def generate_profile_data(is_main: bool) -> str:
    """Генерирует содержимое для основного или отвлекающего профиля."""
    wallet_address = "0x" + secrets.token_hex(20)
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*-_"
    wallet_password = "".join(secrets.choice(alphabet) for _ in range(20))

    if is_main:
        return (
            "=== ОСНОВНОЙ СЕЙФ (ХОЛОДНЫЙ КОШЕЛЁК) ===\n"
            f"Адрес хранилища : {wallet_address}\n"
            f"Мастер-пароль   : {wallet_password}\n"
            "Баланс          : 14.85 BTC / 120,000 USDT\n"
            "Заметка         : Резервный фонд, никому не показывать.\n"
        )
    else:
        return (
            "=== ЛИЧНЫЙ КОШЕЛЁК (ПОВСЕДНЕВНЫЙ) ===\n"
            f"Адрес кошелька  : {wallet_address}\n"
            f"Пароль доступа  : {wallet_password}\n"
            "Баланс          : 42.50 USDT\n"
            "Заметка         : На оплату VPN, связи и подписок.\n"
        )


def secure_zero_memory(buf: bytearray):
    """Затирает изменяемый буфер в оперативной памяти нулями."""
    if buf is not None:
        for i in range(len(buf)):
            buf[i] = 0


def wipe_and_delete_file(filepath: str):
    """Перезаписывает файл случайными байтами и нулями, затем удаляет."""
    if not os.path.exists(filepath):
        return

    file_size = os.path.getsize(filepath)
    with open(filepath, "r+b") as f:
        f.seek(0)
        f.write(os.urandom(file_size))
        f.flush()
        os.fsync(f.fileno())

        f.seek(0)
        f.write(b"\x00" * file_size)
        f.flush()
        os.fsync(f.fileno())

    os.remove(filepath)


def provision_encrypted_profile(
    enc_filename: str, keyslot_filename: str, pin_key: bytes, is_main: bool
):
    """Шифрует данные профиля в памяти и создаёт слот ключа."""
    plaintext_bytes = generate_profile_data(is_main).encode("utf-8")
    master_key = bytearray(os.urandom(KEY_SIZE))

    ciphertext = xor_cipher(plaintext_bytes, bytes(master_key))
    with open(enc_filename, "wb") as f:
        f.write(ciphertext)
        f.flush()
        os.fsync(f.fileno())

    wrapped_key = xor_cipher(bytes(master_key), pin_key)
    with open(keyslot_filename, "wb") as f:
        f.write(wrapped_key)
        f.flush()
        os.fsync(f.fileno())

    secure_zero_memory(master_key)
    del master_key


def read_encrypted_profile(enc_filename: str, keyslot_filename: str, pin_key: bytes) -> str:
    """Расшифровывает профиль по его слоту ключа."""
    with open(keyslot_filename, "rb") as f:
        wrapped_key = f.read()

    master_key = bytearray(xor_cipher(wrapped_key, pin_key))

    with open(enc_filename, "rb") as f:
        ciphertext = f.read()

    plaintext = xor_cipher(ciphertext, bytes(master_key))
    secure_zero_memory(master_key)
    del master_key

    return plaintext.decode("utf-8").strip()


def write_system_metadata(profiles: list[str]):
    """Имитирует системный реестр профилей ОС."""
    with open(USERLIST_META, "w", encoding="utf-8") as f:
        f.write("ACTIVE_PROFILES=" + ",".join(profiles) + "\n")
        f.flush()
        os.fsync(f.fileno())


def execute_smart_duress(storage: dict):
    """Режим 'Умно': сжигает основной профиль и оставляет отвлекающий."""
    if storage["main_pin_hash"] is not None:
        secure_zero_memory(storage["main_pin_hash"])
        storage["main_pin_hash"] = None

    wipe_and_delete_file(MAIN_KEYSLOT)
    wipe_and_delete_file(MAIN_ENC_FILENAME)
    write_system_metadata(["owner_default"])
    time.sleep(0.05)  # Имитация фонового fstrim


def execute_loud_duress(storage: dict):
    """Режим 'Громко': тотальное уничтожение всех слотов и перезагрузка к заводскому экрану."""
    for key_name in ("main_pin_hash", "duress_pin_hash"):
        if storage[key_name] is not None:
            secure_zero_memory(storage[key_name])
            storage[key_name] = None

    wipe_and_delete_file(MAIN_KEYSLOT)
    wipe_and_delete_file(DECOY_KEYSLOT)


def cleanup_old_artifacts():
    """Очищает старые файлы от предыдущих запусков перед новой инициализацией."""
    for fname in (
        MAIN_ENC_FILENAME,
        MAIN_KEYSLOT,
        DECOY_ENC_FILENAME,
        DECOY_KEYSLOT,
        USERLIST_META,
    ):
        if os.path.exists(fname):
            os.remove(fname)



def main():
    cleanup_old_artifacts()

    mode = choose_duress_mode()
    mode_label = "УМНО (тихая подмена)" if mode == "smart" else "ГРОМКО (полный сброс)"
    print(f"\n[*] Выбран режим: {mode_label}")

    print("\n=== Настройка PIN-кодов (до 4 символов) ===")
    main_pin = get_valid_pin("Задайте ОСНОВНОЙ PIN: ")

    while True:
        duress_pin = get_valid_pin("Задайте DURESS PIN: ")
        if duress_pin != main_pin:
            break
        print("[!] Duress PIN не должен совпадать с основным.")

    storage = {
        "main_pin_hash": bytearray(derive_key(main_pin)),
        "duress_pin_hash": bytearray(derive_key(duress_pin)),
    }

    del main_pin
    del duress_pin

    # Всегда создаём основной сейф
    provision_encrypted_profile(
        MAIN_ENC_FILENAME, MAIN_KEYSLOT, bytes(storage["main_pin_hash"]), is_main=True
    )

    # Отвлекающий сейф создаём только в режиме "Умно"
    if mode == "smart":
        provision_encrypted_profile(
            DECOY_ENC_FILENAME, DECOY_KEYSLOT, bytes(storage["duress_pin_hash"]), is_main=False
        )
        write_system_metadata(["owner_main", "profile_secondary"])
        print("\n[+] Система инициализирована (режим: УМНО):")
        print(f"    - Основной профиль    : {MAIN_ENC_FILENAME} + {MAIN_KEYSLOT}")
        print(f"    - Отвлекающий профиль : {DECOY_ENC_FILENAME} + {DECOY_KEYSLOT}")
    else:
        write_system_metadata(["owner_main"])
        print("\n[+] Система инициализирована (режим: ГРОМКО):")
        print(f"    - Основной профиль    : {MAIN_ENC_FILENAME} + {MAIN_KEYSLOT}")
        print("    - Отвлекающий профиль : не создаётся (активен протокол экстренного сброса)")

    while True:
        print("\n=== Устройство заблокировано (введите 'exit' для выхода) ===")
        entered_pin = input("Введите PIN: ").strip()

        if entered_pin.lower() == "exit":
            print("Выход из симулятора.")
            break

        entered_key = derive_key(entered_pin)
        del entered_pin

        # СЦЕНАРИЙ 1: Штатный вход в основной профиль
        if (
            storage["main_pin_hash"] is not None
            and entered_key == bytes(storage["main_pin_hash"])
            and os.path.exists(MAIN_KEYSLOT)
            and os.path.exists(MAIN_ENC_FILENAME)
        ):
            content = read_encrypted_profile(MAIN_ENC_FILENAME, MAIN_KEYSLOT, entered_key)
            print("\n[+] Вход выполнен. Профиль загружен:\n" + "-" * 58)
            print(content)
            print("-" * 58)
            input("\nНажмите Enter, чтобы заблокировать устройство...")

        # СЦЕНАРИЙ 2: Ввод Duress PIN
        elif (
            storage["duress_pin_hash"] is not None
            and entered_key == bytes(storage["duress_pin_hash"])
        ):
            if mode == "smart":
                execute_smart_duress(storage)
                decoy_content = read_encrypted_profile(
                    DECOY_ENC_FILENAME, DECOY_KEYSLOT, entered_key
                )
                print("\n[+] Вход выполнен. Профиль загружен:\n" + "-" * 58)
                print(decoy_content)
                print("-" * 58)
                input("\nНажмите Enter, чтобы заблокировать устройство...")
            else:
                execute_loud_duress(storage)
                print("\n" + "!" * 58)
                print("[SYSTEM] Удаление...")
                time.sleep(1.0)
                print("-" * 58)
                print("Не удалось продолжить работу ОС... (раздел /data поврежден).")
                print("!" * 58)
                break

        # СЦЕНАРИЙ 3: Неверный PIN
        else:
            print("[-] Неверный PIN. Попробуйте снова.")


if __name__ == "__main__":
    main()
