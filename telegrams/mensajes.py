import requests
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from telegram import Update
from datetime import datetime, time
############# CLASE QUE GUARDA LOS MENSAJES QUE SE VAN A ENVIAR A TELEGRAM #############

class MensajesTelegram:
    
    def __init__(self, tasa, moneda, fecha, hora, icono=""):
        self.tasa = tasa
        self.fecha = fecha
        self.hora = hora
        self.moneda = moneda
        self.icono = icono  # emoji o símbolo de la moneda

        
        
        if not self.tasa:
            raise ValueError("Validar la api de tasa del BCV")
        if not self.fecha:
            raise ValueError("Validar la fecha de la tasa")
        if not self.hora:
            raise ValueError("Validar la hora de la tasa")
        
    """
    Genera un mensaje con la tasa del día.
    """ 
    def mensaje_tasa(self):

        return f"{self.icono} La tasa del {self.moneda} es {self.tasa}"
    
    

def enviar_mensaje_telegram(token, chat_id, mensaje):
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
            