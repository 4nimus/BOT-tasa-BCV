from dotenv import load_dotenv
import os
### Se guardara el token y el chat_id en un archivo de configuración orientado a una clase de configuración
class configuracion:
    
    def __init__(self):

        load_dotenv()  # Cargar las variables de entorno desde el archivo .env
        
        # Obtener el token y el chat_id desde las variables de entorno
        self.token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.url = os.getenv('url')
        
        
                # Opcional pero recomendado: Añadir validación para asegurar que las variables se cargaron
        if not self.token:
            raise ValueError("La variable de entorno TELEGRAM_BOT_TOKEN no se encontró o está vacía.")
        if not self.chat_id:
            raise ValueError("La variable de entorno TELEGRAM_CHAT_ID no se encontró o está vacía.")


    def get_token(self):
        """Retorna el token del bot de Telegram."""
        return self.token

    def get_chat_id(self):
        """Retorna el  ID del chat."""
        return self.chat_id
    
    def get_url(self):
        """Retorna la URL configurada."""
        return self.url
    
    def __str__(self):
        """Representación en cadena de la configuración."""
        return f"Token: {self.token}, Chat ID: {self.chat_id}"
    
class SettingConexion:
    
    def __init__(self):
        
        load_dotenv()
        self.conn_vad10 = self.get_conectar_vad10()
        self.conn_vad20 = self.get_conectar_vad20()
        
    def get_conectar_vad10(self):
        #conectar con la base de datos vad10
        user = os.getenv('user')
        password = os.getenv('password')
        host = os.getenv('host')
        database = os.getenv('databaseVad10')

        conn:str = f'mssql+pymssql://{user}:{password}@{host}/{database}' 
        return conn
    
    def get_conectar_vad20(self):
        
        user = os.getenv('user')
        password = os.getenv('password')
        host = os.getenv('host')
        database = os.getenv('databaseVa20')