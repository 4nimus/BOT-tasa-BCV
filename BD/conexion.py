from setting import SettingConexion
from sqlalchemy.orm import sessionmaker
import sqlalchemy
import pyodbc 

################################ Conexion a la base de datos ###########################################

class Conexion:
    
    def __init__(self):
        """Initializes the connection to the SQL Server database."""
        self.engine = self.create_engine()
        self.connection = self.engine.connect()
            
    
    def create_session(self):
        """Establishes the session to the SQL Server database."""
        Session = sessionmaker(bind=self.engine)
        session = Session()
        return session
    
    def create_engine(self):
        """Creates the engine for querying the SQL Server database."""
        sql = SettingConexion().conn_vad10
        engine = sqlalchemy.create_engine(sql)
        return engine
    
    def close_session(self):
        """Closes the session and connection to the SQL Server database."""
        self.connection.close()
        self.session.close()