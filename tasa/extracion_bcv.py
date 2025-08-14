from setting import configuracion # Corregido a Configuracion con 'C' mayúscula
# from bs4 import BeautifulSoup # Ya no necesitas BeautifulSoup si usas lxml para XPath
from lxml import html # Importa lxml para usar XPath
import requests

def obtener_tasa(xpath_valor, xpath_logo):
    config = configuracion() # Instancia la clase con 'C' mayúscula
    url = config.get_url() # Llama al método para obtener la URL

    try:
        # --- SOLUCIÓN TEMPORAL: Deshabilitar verificación SSL ---
        # (Se recomienda solucionar el error de certificado correctamente actualizando certifi)
        response = requests.get(url, verify=False) 
        response.raise_for_status() # Lanza una excepción para errores HTTP
        
        # *** CORRECCIÓN CLAVE: Usar lxml.html para parsear el contenido para XPath ***
        tree = html.fromstring(response.content) # Crea un objeto lxml Tree
        
        #xpath monto y dolar
        xpath_monto = xpath_valor if xpath_valor else "//span[@class='value']"
        xpath_logo = xpath_logo if xpath_logo else "//img[@class='logo']"
        
        
        # *** CORRECCIÓN CLAVE: Llamar a .xpath() sobre el objeto 'tree' de lxml ***
        #DOLAR
        elemento_monto = tree.xpath(xpath_monto) 
        elemento_logo = tree.xpath(xpath_logo)

        if not elemento_monto or not elemento_logo:
            return "No se pudo encontrar el elemento de la tasa del dólar o el logo."
        else:
            tasa_texto = elemento_monto[0].text_content().strip()
            logo_url = elemento_logo[0].get('src') if elemento_logo else "No hay logo disponible"

        # Reemplaza la coma por punto para convertir a float dolar
        try:
            tasa_float = round(float(tasa_texto.replace(',', '.')), 4)
        except ValueError:
            return f"No se pudo convertir la tasa '{tasa_texto}' a número."

        # Imprime las tasas y los logos
        return {'tasa_bcv': tasa_float, 'logo_bcv': logo_url}
    
    
    except requests.exceptions.RequestException as e:
        return f"Error al acceder a la página del BCV: {e}"
    except IndexError:
        # Esto ocurre si elemento_dolar está vacío (el XPath no encontró nada)
        return "No se pudo extraer la tasa del dólar. El XPath no encontró el elemento (IndexError)."
    except Exception as e:
        # Captura cualquier otro error inesperado y muestra su tipo
        return f"Ocurrió un error inesperado al extraer la tasa: {type(e).__name__}: {e}"
