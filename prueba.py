from setting import configuracion
import requests

# Reemplaza con tu token de bot y tu ID de chat
conf = configuracion()

TOKEN = conf.get_token() # Tu token API
CHAT_ID = conf.get_chat_id() # Tu ID de chat

def enviar_mensaje_telegram(token, chat_id, mensaje):
    """
    Envía un mensaje de texto a un chat específico de Telegram.
    """
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": mensaje
    }
    try:
        response = requests.post(url, data=payload)
        response.raise_for_status() # Lanza una excepción para códigos de estado de error (4xx o 5xx)
        print(f"Mensaje enviado con éxito: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"Error al enviar el mensaje: {e}")
        if response is not None:
            print(f"Respuesta del servidor: {response.text}")

if __name__ == "__main__":
    print("Enviando mensaje a Telegram...")
    print(f"Token: {TOKEN}, Chat ID: {CHAT_ID}")
    enviar_mensaje_telegram(TOKEN, CHAT_ID, MENSAJE)