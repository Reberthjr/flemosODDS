import csv
import requests
import datetime
import pywhatkit as kit
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

def enviar_odds_do_dia_periodicamente():
    import threading
    def enviar_odds_do_dia():
        hoje = datetime.datetime.now().strftime('%Y-%m-%d')
        odds_do_dia = []
        try:
            with open('odds.csv', 'r', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                for row in reader:
                    if len(row) >= 3 and row[0].startswith(hoje):
                        odds_do_dia.append(f"{row[1]} | Odd: {row[2]}")
        except FileNotFoundError:
            pass
        if odds_do_dia:
            mensagem = montar_mensagem(odds_do_dia)
            print("Mensagem de todas odds do dia:\n", mensagem)
            enviar_telegram(mensagem, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
        else:
            print("Nenhuma odd registrada hoje para enviar.")

    def agendar_envio():
        while True:
            agora = datetime.datetime.now()
            proxima = agora.replace(hour=14, minute=0, second=0, microsecond=0)
            if agora > proxima:
                # Se já passou das 14h, agenda para daqui a 2 horas múltiplas
                horas_passadas = (agora.hour - 14) % 2
                proxima = agora.replace(hour=agora.hour + (2 - horas_passadas), minute=0, second=0, microsecond=0)
            espera = (proxima - agora).total_seconds()
            if espera > 0:
                print(f"Aguardando {int(espera // 60)} minutos para enviar odds do dia...")
                time.sleep(espera)
            enviar_odds_do_dia()
            time.sleep(2 * 60 * 60)  # Aguarda 2 horas

    threading.Thread(target=agendar_envio, daemon=True).start()
def odds_novas(odds_dict):
    # Lê odds já registradas no CSV
    odds_registradas = set()
    try:
        with open('odds.csv', 'r', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                if len(row) >= 3:
                    odds_registradas.add(f"{row[1]}|{row[2]}")
    except FileNotFoundError:
        pass
    # Filtra apenas odds novas
    novas = []
    for v in odds_dict.values():
        chave = f"{v['descricao']}|{v['odd']}"
        if chave not in odds_registradas:
            novas.append(v)
    return novas


# CONFIGURAÇÕES DO BOT
# Dados do Telegram
TELEGRAM_BOT_TOKEN = "8242464850:AAEDneNPZFjVZBhaI-Pkw2K5JKl8itPfIUo"
TELEGRAM_CHAT_ID = "-1003002607934"


# URL da API da BetEsporte (liga com Super Odd)
URL = "https://betesporte.bet.br/sports/desktop"
# FUNÇÕES
def extrair_super_odds():
    url = "https://betesporte.bet.br/sports/desktop/sport-league/999/4200000001"
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get(url)
    time.sleep(5)  # Aguarda o carregamento da página

    # Fechar pop-up de cookies se aparecer
    try:
        ok_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'OK') or contains(text(), 'Ok')]")
        ok_btn.click()
        time.sleep(1)
    except Exception:
        pass

    # Fechar outros overlays ou pop-ups conhecidos
    try:
        close_btns = driver.find_elements(By.XPATH, "//button[contains(@class, 'close') or contains(@aria-label, 'Fechar')]")
        for btn in close_btns:
            btn.click()
            time.sleep(0.5)
    except Exception:
        pass

    # Clica para abrir a aba "Super ODD" no menu lateral
    try:
        super_odd_menu = driver.find_element(By.XPATH, "//span[contains(text(), 'Super ODD')]")
        super_odd_menu.click()
        time.sleep(2)
    except Exception:
        pass

    # Clica na opção "Super ODD" dentro da aba
    try:
        super_odd_option = driver.find_element(By.XPATH, "//div[contains(@class, 'menuItem') and .//span[contains(text(), 'Super ODD')]]")
        super_odd_option.click()
        time.sleep(3)
    except Exception:
        pass

    # Encontra todos os cards de odds
    cards = driver.find_elements(By.CSS_SELECTOR, "div.countryCard > div.countryCard-game")
    Oddlist = {}
    for i, card in enumerate(cards, start=1):
        # Encontra linhas de apostas dentro do card
        description = card.find_element(By.CSS_SELECTOR, ".name").text
        Odd = card.find_element(By.CSS_SELECTOR, ".oddValue").text
        Oddlist[i] = {"descricao": description, "odd": Odd}
    driver.quit()
    return Oddlist


def registrar_odds_csv(odds_dict):
    with open('odds.csv', 'a', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        for v in odds_dict.values():
            writer.writerow([now, v['descricao'], v['odd']])

def registrar_odds_csv(odds_dict):
    with open('odds.csv', 'a', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        for v in odds_dict.values():
            writer.writerow([now, v['descricao'], v['odd']])
    url = "https://betesporte.bet.br/sports/desktop/sport-league/999/4200000001"
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get(url)
    time.sleep(5)  # Aguarda o carregamento da página

    # Fechar pop-up de cookies se aparecer
    try:
        ok_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'OK') or contains(text(), 'Ok')]")
        ok_btn.click()
        time.sleep(1)
    except Exception:
        pass

    # Fechar outros overlays ou pop-ups conhecidos
    try:
        close_btns = driver.find_elements(By.XPATH, "//button[contains(@class, 'close') or contains(@aria-label, 'Fechar')]")
        for btn in close_btns:
            btn.click()
            time.sleep(0.5)
    except Exception:
        pass

    # Clica para abrir a aba "Super ODD" no menu lateral
    try:
        super_odd_menu = driver.find_element(By.XPATH, "//span[contains(text(), 'Super ODD')]")
        super_odd_menu.click()
        time.sleep(2)
    except Exception:
        pass

    # Clica na opção "Super ODD" dentro da aba
    try:
        super_odd_option = driver.find_element(By.XPATH, "//div[contains(@class, 'menuItem') and .//span[contains(text(), 'Super ODD')]]")
        super_odd_option.click()
        time.sleep(3)
    except Exception:
        pass

    # Encontra todos os cards de odds
    cards = driver.find_elements(By.CSS_SELECTOR, "div.countryCard > div.countryCard-game")
    Oddlist = {}
    for i, card in enumerate(cards, start=1):
        # Encontra linhas de apostas dentro do card
        description = card.find_element(By.CSS_SELECTOR, ".name").text
        Odd = card.find_element(By.CSS_SELECTOR, ".oddValue").text
        Oddlist[i] = {"descricao": description, "odd": Odd} 
    driver.quit()
    return Oddlist

def buscar_super_odds():
    """Busca as Super Odd direto da API."""
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(URL, headers=headers)

    if response.status_code != 200:
        print("❌ Erro ao acessar API:", response.status_code)
        print("Conteúdo da resposta:", response.text)
        return []

    try:
        data = response.json()
    except Exception as e:
        print("❌ Erro ao decodificar JSON:", e)
        print("Conteúdo da resposta:", response.text)
        return []

    odds = []
    # Percorrer eventos e extrair odds
    for evento in data.get("data", []):
        mercado_nome = evento.get("market_name", "")
        odd_valor = evento.get("odds", "")
        horario = evento.get("start_date", "")
        time1 = evento.get("home_team", {}).get("name", "")
        time2 = evento.get("away_team", {}).get("name", "")

        odds.append(f"{horario} | {time1} x {time2} | {mercado_nome} | Odd: {odd_valor}")

    return odds


def montar_mensagem(odds):
    """Formata a mensagem para WhatsApp."""
    if not odds:
        return "⚠️ Nenhuma Super Odd encontrada no momento."

    mensagem = "💲💰 SUPER ODD do dia 💲🔥\n"
    mensagem += "━━━━━━━━━━━━━━━━━━━━━━\n"
    for odd in odds:
        mensagem += f"👉 {odd}\n"
        mensagem += "----------------------\n"
    mensagem += "🎯 Aproveite e boa sorte!"
    return mensagem



def enviar_telegram(mensagem, bot_token, chat_id):
    print("✅ Enviando mensagem para Telegram...")
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {"chat_id": chat_id, "text": mensagem}
    try:
        response = requests.post(url, data=payload)
        if response.status_code == 200:
            print("Mensagem enviada com sucesso para o Telegram!")
        else:
            print(f"Erro ao enviar para Telegram: {response.text}")
    except Exception as e:
        print(f"Erro ao enviar para Telegram: {e}")
# MAIN

if __name__ == "__main__":
    while True:
        super_odds = extrair_super_odds()
        novas_odds = odds_novas(super_odds)
        if novas_odds:
            registrar_odds_csv({i+1: v for i, v in enumerate(novas_odds)})
            odds_formatadas = [f"{v['descricao']} | Odd: {str(v['odd'])}" for v in novas_odds]
            mensagem = montar_mensagem(odds_formatadas)
            print("Mensagem gerada:\n", mensagem)
            enviar_telegram(mensagem, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
        time.sleep(600)