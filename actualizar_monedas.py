from BD.conexion import Conexion
from BD.querys import QuerySQL
from sqlalchemy import text
from datetime import datetime

conexion = Conexion()
sql = QuerySQL()

def get_update_moneda(Valor, moneda):

    def get_moneda(nombre_moneda):
        monedas = {
            "DOLAR": "0000000002",
            "EURO": "0000000003"
        }
        return monedas.get(nombre_moneda.upper())

    update_monedas = text(sql.update_ma_monedas())
    valor = Valor
    Observacion = f'Actualizacion por python {datetime.now()}'
    Monedas = get_moneda(moneda)

    parametros_para_ejecutar = [
        {
            'valor': Valor,
            'observacion': Observacion,
            'moneda': Monedas
        }
    ]

    with conexion.engine.connect() as connection:
        try:
            connection.execute(update_monedas,parametros_para_ejecutar)
            connection.commit()
            print("Actualización realizada con éxito.")
        except Exception  as e:
            print("Error al actualizar la moneda: ", e)


