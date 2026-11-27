# 🔐 Silent Duress PIN Simulator (PoC) / Симулятор тихого Duress PIN

> *"He won't even notice the swap, yet he gets nothing."*
> *«Он даже не заметит подмены, но ничего не получит».*

An educational Proof of Concept (PoC) solving the "loud" Duress PIN problem via seamless decoy switching and background cryptographic erasure.
Образовательный прототип (PoC), решающий проблему «громкого» срабатывания Duress PIN через бесшовное переключение на приманку и фоновое криптографическое стирание.

---

## 🌍 Language / Язык
* [English](#english)
* [Русский](#русский)

---

## English

This project is an educational Proof of Concept built with pure Python. It demonstrates how to solve the main architectural flaw of traditional Duress PIN implementations (such as GrapheneOS), where triggering a duress code causes a visible factory reset—destroying **Plausible Deniability**.

### ✨ Features
* **Two Duress Strategies:** Compare **Smart (Silent)** mode against **Loud** mode in real time.
* **Plausible Deniability (Smart Mode):** Entering the Duress PIN unlocks the system normally into a realistic everyday `decoy` wallet profile while silently wiping the main keyslot (`keyslot_main.bin`) and container (`vault_main.zero`) in the background.
* **Metadata Cleanup:** Updates the mock OS profile registry (`system_userlist.meta`) to leave zero traces of a secondary workspace.
* **Zero Dependencies:** Written using only standard Python 3 libraries (`os`, `hashlib`, `secrets`, `string`, `time`).

### 🚀 How to Run

#### 1. Prerequisites
* **Linux / macOS / Windows:** Python 3.x (no third-party packages required).

#### 2. Execution
Clone the repository and run the script:
```bash
git clone https://github.com
cd YOUR_REPO
python main.py
```
*Replace `main.py` with the actual name of your script file.*

### ⚠️ Security Notice
This script is an educational prototype demonstrating profile isolation and cryptographic erasure logic. For demonstration clarity, it uses a custom `SHA-256` + `XOR` stream cipher and single-pass PIN hashing. Production systems must use authenticated encryption (**AES-GCM** / **ChaCha20-Poly1305**) and salted memory-hard KDFs (**Argon2id** / **PBKDF2**).

### 📄 License
This project is licensed under the **BSD Zero Clause License (0BSD)** — feel free to use, modify, and share without any restrictions!

---

## Русский

Этот проект представляет собой образовательный концепт (PoC), написанный на чистом Python. Он решает главную архитектурную проблему классических реализаций Duress PIN (как в GrapheneOS), где ввод кода принуждения запускает видимый сброс устройства («взрыв двери банка») и полностью лишает пользователя **правдоподобного отрицания (Plausible Deniability)**.

### ✨ Особенности
* **Две стратегии реагирования:** Сравните в реальном времени режим **«Умно» (тихая подмена)** и режим **«Громко» (экстренный сброс)**.
* **Правдоподобное отрицание (Режим «Умно»):** Ввод Duress PIN штатно открывает правдоподобный «повседневный» профиль (`decoy`), одновременно в фоне перезаписывая слот ключа основного сейфа (`keyslot_main.bin`) и основной контейнер (`vault_main.zero`).
* **Зачистка метаданных:** Системный реестр профилей (`system_userlist.meta`) перезаписывается так, чтобы в системе не оставалось следов существования второго пространства.
* **Без сторонних зависимостей:** Используется только стандартная библиотека Python 3 (`os`, `hashlib`, `secrets`, `string`, `time`).

### 🚀 Как запустить

#### 1. Подготовка
* **Linux / macOS / Windows:** Нужен только Python 3.x (установка дополнительных библиотек не требуется).

#### 2. Запуск
Склонируйте репозиторий и запустите скрипт:
```bash
git clone https://github.com
cd YOUR_REPO
python main.py
```
*Замените `main.py` на имя вашего файла со скриптом.*

### ⚠️ Важное примечание по безопасности
Скрипт создан исключительно для демонстрации логики управления профилями и криптографического стирания. Для наглядности в коде используется потоковый шифр на базе `SHA-256` + `XOR` и одиночное хеширование PIN. В боевых системах должны применяться аутентифицированное шифрование (**AES-GCM** / **ChaCha20-Poly1305**) и стойкие функции формирования ключа с солью (**Argon2id** / **PBKDF2**).

### 📄 Лицензия
Этот проект распространяется под лицензией **BSD Zero Clause License (0BSD)** — вы можете свободно использовать, изменять и внедрять этот код и идею без каких-либо ограничений!
