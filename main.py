from flask import Flask, render_template, request, redirect, url_for
from project_db import Conversion, Session, init_db
import requests

app = Flask(__name__)

# Ініціалізація БД при запуску
init_db()

def get_exchange_rates():
    try:
        response = requests.get('https://api.privatbank.ua/p24api/pubinfo?json&exchange&coursid=5')
        data = response.json()
        # Створюємо словник курсів відносно гривні
        rates = {item['ccy']: float(item['sale']) for item in data if item['ccy'] in ['USD', 'EUR']}
        rates['UAH'] = 1.0
        return rates
    except Exception as e:
        print(f"Помилка АПІ: {e}")
        return None

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    last_conversions = []
    
    # Отримуємо останні 5 конвертацій з бази
    with Session() as session:
        last_conversions = session.query(Conversion).order_by(Conversion.created_at.desc()).limit(5).all()

    if request.method == 'POST':
        from_curr = request.form.get('from_currency')
        to_curr = request.form.get('to_currency')
        try:
            amount = float(request.form.get('amount', 0))
        except ValueError:
            return redirect(url_for('index'))

        rates = get_exchange_rates()
        
        if rates and from_curr in rates and to_curr in rates:
            # Логіка: переводимо в UAH, потім у цільову валюту
            amount_in_uah = amount * rates[from_curr]
            converted = amount_in_uah / rates[to_curr]
            result_val = round(converted, 2)

            # Зберігаємо в БД
            with Session() as session:
                new_conv = Conversion(
                    from_currency=from_curr,
                    to_currency=to_curr,
                    amount=amount,
                    result=result_val
                )
                session.add(new_conv)
                session.commit()
            
            return render_template('index.html', result=result_val, from_curr=from_curr, 
                                   to_curr=to_curr, amount=amount, history=last_conversions)

    return render_template('index.html', history=last_conversions)

if __name__ == '__main__':
    app.run(debug=True)