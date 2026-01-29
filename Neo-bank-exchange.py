import sqlite3, requests, random

con = sqlite3.connect('Neo-bank-exchange.db')
cur = con.cursor()
cur.execute('CREATE TABLE IF NOT EXISTS u(id INT PRIMARY KEY, bal REAL, usd REAL DEFAULT 0.0)')
try:
    cur.execute('ALTER TABLE u ADD COLUMN usd REAL DEFAULT 0.0')
except:
    pass

cur.execute("SELECT COUNT(*) FROM u")
if cur.fetchone()[0] < 50:
    for _ in range(100):
        rid = random.randint(10000, 99999)
        rbal = round(random.uniform(500, 50000), 2)
        rusd = round(random.uniform(0, 2000), 2)
        cur.execute("INSERT OR IGNORE INTO u VALUES (?, ?, ?)", (rid, rbal, rusd))
    con.commit()

uid = 777
cur.execute('INSERT OR IGNORE INTO u VALUES (?, 0.0, 0.0)', (uid,))
con.commit()

try:
    while True:
        cur.execute('SELECT bal, usd FROM u WHERE id=?', (uid,))
        uah, usdb = cur.fetchone()

        print(f"\n--- ID: {uid} | UAH: {uah:.2f} | USD: {usdb:.2f} ---")
        print("1. Поповнити | 2. Зняти | 3. Переказ | 4. Курс | 5. ОБМІН | 6. Клієнти | 7. Вихід")
        op = input("> ")

        if op == '1':
            try:
                v = float(input("Сума UAH: "))
                cur.execute('UPDATE u SET bal = bal + ? WHERE id=?', (v, uid))
                con.commit()
            except:
                pass

        elif op == '2':
            try:
                v = float(input("Сума UAH: "))
                if uah >= v:
                    cur.execute('UPDATE u SET bal = bal - ? WHERE id=?', (v, uid))
                    con.commit()
                else:
                    print("Мало грн")
            except:
                pass

        elif op == '3':
            try:
                to_id = int(input("ID отримувача: "))
                if to_id == uid: continue
                v = float(input("Сума UAH: "))

                if not cur.execute('SELECT id FROM u WHERE id=?', (to_id,)).fetchone():
                    print("Не знайдено")
                    continue

                if uah >= v:
                    cur.execute('UPDATE u SET bal = bal - ? WHERE id=?', (v, uid))
                    cur.execute('UPDATE u SET bal = bal + ? WHERE id=?', (v, to_id))
                    con.commit()
                    print("Успішно!")
                else:
                    print("Мало коштів")
            except:
                print("Помилка")

        elif op == '4':
            try:
                d = requests.get("https://api.monobank.ua/bank/currency").json()
                rate = next((x for x in d if x['currencyCodeA'] == 840 and x['currencyCodeB'] == 980), None)
                if rate: print(f"USD: Купівля {rate['rateBuy']} | Продаж {rate['rateSell']}")
            except:
                print("API Error")

        elif op == '5':
            try:
                d = requests.get("https://api.monobank.ua/bank/currency").json()
                rate = next((x for x in d if x['currencyCodeA'] == 840 and x['currencyCodeB'] == 980), None)
                if not rate:
                    print("Курс недоступний")
                    continue

                buy = rate['rateBuy']
                sell = rate['rateSell']

                print(f"Курс: Купити USD по {sell} | Здати USD по {buy}")
                act = input("1 - Купити USD, 2 - Здати USD: ")

                if act == '1':
                    amt = float(input("Скільки USD купити: "))
                    cost = amt * sell
                    if uah >= cost:
                        cur.execute('UPDATE u SET bal=bal-?, usd=usd+? WHERE id=?', (cost, amt, uid))
                        con.commit()
                        print(f"Куплено {amt} USD")
                    else:
                        print(f"Треба {cost:.2f} грн")

                elif act == '2':
                    amt = float(input("Скільки USD здати: "))
                    gain = amt * buy
                    if usdb >= amt:
                        cur.execute('UPDATE u SET bal=bal+?, usd=usd-? WHERE id=?', (gain, amt, uid))
                        con.commit()
                        print(f"Отримано {gain:.2f} UAH")
                    else:
                        print("Не вистачає USD")
            except:
                print("Помилка")

        elif op == '6':
            cur.execute('SELECT id, bal FROM u LIMIT 10')
            print("\n--- Топ 10 клієнтів ---")
            for row in cur.fetchall():
                print(f"ID: {row[0]} | Баланс: {row[1]:.2f} грн")

        elif op == '7':
            break

except KeyboardInterrupt:
    print("\nРоботу завершено примусово.")
    con.close()