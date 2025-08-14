from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from setting import configuracion
from tasa.extracion_bcv import obtener_tasa
from telegrams.mensajes import MensajesTelegram
from datetime import datetime, time
from actualizar_monedas import get_update_moneda
from zoneinfo import ZoneInfo  # Python 3.9+
import urllib3
import traceback

# --- 1. Configuración del Bot ---
config = configuracion()
TOKEN = config.get_token()
CHAT_ID_ADMIN = config.get_chat_id()  # Debe ser str o int válido (del admin)
CHAT_ID_ADMIN2= 1755250544

# 🔑 Clave secreta para confirmar la actualización
CLAVE_ACTUALIZACION = "9852"

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Guardar solicitudes pendientes de confirmación
pendientes_confirmacion = {}

# --- 2. XPaths de Monedas Centralizados ---
XPATHS_MONEDAS = {
    "dolar": {
        "valor": '//*[@id="dolar"]/div/div/div[2]/strong',
        "logo": '//*[@id="dolar"]/div/div/div[1]/img'
    },
    "euro": {
        "valor": '//*[@id="euro"]/div/div/div[2]/strong',
        "logo": '//*[@id="euro"]/div/div/div[1]/img'
    }
}

# Zona horaria y hora de envío (ajusta si no estás en Caracas)
TZ = ZoneInfo("America/Caracas")
HORA_ENVIO = time(9, 15, tzinfo=TZ)  # <-- cámbiala a la hora que quieras

# --- 3. Funciones del Bot ---
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    first_name = user.first_name
    await update.message.reply_html(
        f"👋 ¡Hola, {user.mention_html()}!\n\n"
        "📊 <b>Bienvenido al Bot Oficial de Tasas del BCV ADMINISTRADORES UNIDOS</b>\n"
        "Aquí puedes consultar las tasas oficiales actualizadas.\n\n"
        "⚡ <b>Comandos disponibles:</b>\n"
        "💵 /dolar – Ver tasa oficial del Dólar\n"
        "💶 /euro – Ver tasa oficial del Euro\n"
        "📅 /tasas_hoy – Ver todas las tasas de hoy\n"
        "🛠️ /actualizar_bd – <i>(Solo admin)</i> Actualizar tasas en la base de datos\n\n"
        "ℹ️ Las tasas provienen directamente del <b>Banco Central de Venezuela</b>."
    )
        # Muestra en consola
    print(f"👤 Nuevo usuario: {first_name} | ID: {user_id}")


async def send_daily_rates_scheduled(bot_instance, chat_id=None):
    """Obtiene tasas, actualiza BD y envía el mensaje."""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Ejecutando envío de tasas.")
    now = datetime.now(TZ)
    fecha_actual = now.strftime("%Y/%m/%d")
    hora_actual = now.strftime("%H:%M")

    ICONOS_MONEDAS = {
        "dolar": "💵💲",
        "euro": "💶 €"
    }
    
    mensajes_monedas = []
    for moneda_nombre, xpaths in XPATHS_MONEDAS.items():
        try:
            resultado_extraccion = obtener_tasa(xpaths["valor"], xpaths["logo"])
            if isinstance(resultado_extraccion, dict):
                monto = resultado_extraccion['tasa_bcv']

                # Intentar actualizar BD y capturar error
                try:
                    get_update_moneda(monto, moneda_nombre)
                except Exception as e:
                    error_msg = (
                        f"⚠️ <b>Error al actualizar BD</b>\n"
                        f"Moneda: {moneda_nombre.capitalize()}\n"
                        f"Fecha: {fecha_actual} {hora_actual}\n"
                        f"Error: {str(e)}"
                    )
                    await bot_instance.send_message(chat_id=CHAT_ID_ADMIN, text=error_msg, parse_mode="HTML")

                # Crear mensaje de tasa para envío
                mensaje_tasa = MensajesTelegram(
                    icono=ICONOS_MONEDAS.get(moneda_nombre),
                    tasa=monto,
                    moneda=moneda_nombre.capitalize(),
                    fecha=fecha_actual,
                    hora=hora_actual
                ).mensaje_tasa()
                mensajes_monedas.append(mensaje_tasa)
            else:
                mensajes_monedas.append(f"⚠️ Error con {moneda_nombre}: {resultado_extraccion}")
        except Exception as e:
            mensajes_monedas.append(f"⚠️ Error inesperado con {moneda_nombre}: {e}")

    fecha = datetime.now().strftime('%d/%m/%Y')
    hora = datetime.now().strftime('%H:%M')
    mensaje_final = "\n\n".join(mensajes_monedas) or "No se pudo obtener ninguna tasa en este momento."
    destino = CHAT_ID_ADMIN if chat_id is None else chat_id
    await bot_instance.send_message(chat_id=destino, text=f"📢 Tasas oficiales del día {fecha} a la hora {hora}:\n\n{mensaje_final}")
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Enviado a {destino}")

# Job del scheduler (SIEMPRE envía al admin)
async def envio_automatico(context: ContextTypes.DEFAULT_TYPE):
    await send_daily_rates_scheduled(context.bot, chat_id=CHAT_ID_ADMIN)

# Comando manual
async def tasas_hoy_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Obteniendo tasas, un momento…")
    await send_daily_rates_scheduled(context.bot, chat_id=update.effective_chat.id)

# Handlers por moneda
async def get_single_tasa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    moneda_nombre = update.message.text[1:].lower()
    xpaths = XPATHS_MONEDAS.get(moneda_nombre)
    if not xpaths:
        await update.message.reply_text(f"Comando no reconocido: /{moneda_nombre}")
        return

    ICONOS_MONEDAS = {
    "dolar": "💵💲",
    "euro" : "💶 € "
    }
            
    now = datetime.now(TZ)
    fecha_actual = now.strftime("%Y/%m/%d")
    hora_actual = now.strftime("%H:%M")
    resultado_extraccion = obtener_tasa(xpaths["valor"], xpaths["logo"])

    if isinstance(resultado_extraccion, dict):
        monto = resultado_extraccion['tasa_bcv']
        mensaje_tasa = MensajesTelegram(
            icono=ICONOS_MONEDAS.get(moneda_nombre, ""),
            tasa=monto,
            moneda=moneda_nombre.capitalize(),
            fecha=fecha_actual,
            hora=hora_actual
        ).mensaje_tasa()
        await update.message.reply_text(mensaje_tasa)
    else:
        await update.message.reply_text(f"Hubo un problema con {moneda_nombre.capitalize()}: {resultado_extraccion}")

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_html(
        f"📊 <b>Bienvenido al Bot Oficial de Tasas del BCV ADMINISTRADORES UNIDOS</b>\n"
        "Aquí puedes consultar las tasas oficiales actualizadas.\n\n"
        "⚡ <b>Comandos disponibles:</b>\n"
        "💵 /dolar – Ver tasa oficial del Dólar\n"
        "💶 /euro – Ver tasa oficial del Euro\n"
        "📅 /tasas_hoy – Ver todas las tasas de hoy\n"
        "🛠️ /actualizar_bd – <i>(Solo admin)</i> Actualizar tasas en la base de datos\n\n"
        "ℹ️ Las tasas provienen directamente del <b>Banco Central de Venezuela</b>."
        )

# Nuevo comando para actualizar BD manualmente
async def actualizar_bd_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    # Verificar si es el admin
    if str(user_id) not in [str(CHAT_ID_ADMIN), str(CHAT_ID_ADMIN2)] :
        await update.message.reply_text(f"❌ No tienes permisos para actualizar la base de datos.{user_id} y {CHAT_ID_ADMIN2}")
        return
    
    
    # Guardar solicitud de clave con tiempo límite
    pendientes_confirmacion[user_id] = datetime.now(TZ)
    await update.message.reply_text(
        "⚠️ Estás a punto de ACTUALIZAR la base de datos.\n"
        "🔑 Introduce la clave secreta en los próximos 30 segundos para continuar."
    )

async def manejar_confirmacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    texto = update.message.text.strip()

    # Verificar si hay una solicitud pendiente
    if user_id in pendientes_confirmacion:
        tiempo_solicitud = pendientes_confirmacion[user_id]
        if (datetime.now(TZ) - tiempo_solicitud).seconds <= 30 and texto == CLAVE_ACTUALIZACION:
            await update.message.reply_text("🔄 Clave correcta. Actualizando tasas en la base de datos...")


            now = datetime.now(TZ)
            fecha_actual = now.strftime("%Y/%m/%d")
            hora_actual = now.strftime("%H:%M")

            ICONOS_MONEDAS = {
                    "dolar": "💵",
                    "euro": "💶"
                }

            for moneda_nombre, xpaths in XPATHS_MONEDAS.items():
                try:
                    resultado_extraccion = obtener_tasa(xpaths["valor"], xpaths["logo"])
                    if isinstance(resultado_extraccion, dict):
                        monto = resultado_extraccion['tasa_bcv']
                        get_update_moneda(monto, moneda_nombre)
                        await update.message.reply_text(
                            f"{ICONOS_MONEDAS[moneda_nombre]} {moneda_nombre.capitalize()} actualizado en BD: {monto}"
                        )
                    else:
                        await update.message.reply_text(f"⚠️ Error con {moneda_nombre}: {resultado_extraccion}")
                except Exception as e:
                    await update.message.reply_text(f"⚠️ Error inesperado con {moneda_nombre}: {e}")

            await update.message.reply_text("✅ Actualización completada.")
        else:
            await update.message.reply_text("❌ Clave incorrecta o tiempo excedido.")
            
# --- NUEVO: Handler global de errores ---
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Captura cualquier excepción y avisa al admin sin detener el bot."""
    ahora = datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S")
    
    # Mensaje breve para admin
    mensaje_admin = (
        f"⚠️ <b>Error en el bot</b>\n"
        f"🕒 {ahora}\n"
        f"💬 {update.effective_message.text if update and hasattr(update, 'effective_message') and update.effective_message else 'Sin mensaje'}\n"
        f"📌 Tipo: {type(context.error).__name__}\n"
        f"🛑 {str(context.error)}"
    )

    # Enviar mensaje al admin (si es posible)
    try:
        await context.bot.send_message(chat_id=CHAT_ID_ADMIN, text=mensaje_admin, parse_mode="HTML")
    except Exception as e:
        print(f"[ERROR al notificar admin]: {e}")

    # Log detallado en consola
    print("\n" + "="*60)
    print(f"[{ahora}] ❌ EXCEPCIÓN CAPTURADA")
    traceback.print_exception(type(context.error), context.error, context.error.__traceback__)
    print("="*60 + "\n")
    
    # Borrar solicitud pendiente
    pendientes_confirmacion.pop(user_id, None)
def main():
    print("Iniciando el bot de Telegram y programando envío automático…")
    application = Application.builder().token(TOKEN).build()
    
    # Programar envío diario (SOLO ADMIN)
    application.job_queue.run_daily(
        envio_automatico,
        time=HORA_ENVIO,
        name="envio_tasas_diarias"
    )
    print(f"✅ Programado envío diario a las {HORA_ENVIO} (TZ: {TZ}) para CHAT_ID_ADMIN={CHAT_ID_ADMIN}")

    # Handlers de comandos
    application.add_handler(CommandHandler("inicio", start_command))
    application.add_handler(CommandHandler("tasas_hoy", tasas_hoy_command))
    application.add_handler(CommandHandler("actualizar_bd", actualizar_bd_command))
    
    for moneda_cmd in XPATHS_MONEDAS.keys():
        application.add_handler(CommandHandler(moneda_cmd, get_single_tasa))
        
    # 🔹 Agregar el manejador global de errores
    application.add_error_handler(error_handler)

    # Handler único para texto normal y clave
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, manejar_texto))

    application.run_polling(allowed_updates=Update.ALL_TYPES)

async def manejar_texto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Procesa cualquier texto que no sea comando: clave de actualización o mensaje normal."""
    user_id = update.effective_user.id
    texto = update.message.text.strip()

    # Si hay solicitud pendiente de clave
    if user_id in pendientes_confirmacion:
        tiempo_solicitud = pendientes_confirmacion[user_id]
        if (datetime.now(TZ) - tiempo_solicitud).seconds <= 30 and texto == CLAVE_ACTUALIZACION:
            await update.message.reply_text("🔄 Clave correcta. Actualizando tasas en la base de datos...")
            await actualizar_tasas_bd(update)
        else:
            await update.message.reply_text("❌ Clave incorrecta o tiempo excedido.")
        
        pendientes_confirmacion.pop(user_id, None)
        return

    # Si no es clave, mostramos el mensaje normal
    await echo(update, context)
    
async def actualizar_tasas_bd(update: Update):
    """Actualiza todas las monedas en la base de datos."""
    now = datetime.now(TZ)
    fecha_actual = now.strftime("%Y/%m/%d")
    hora_actual = now.strftime("%H:%M")

    ICONOS_MONEDAS = {
        "dolar": "💵",
        "euro": "💶"
    }

    for moneda_nombre, xpaths in XPATHS_MONEDAS.items():
        try:
            resultado_extraccion = obtener_tasa(xpaths["valor"], xpaths["logo"])
            if isinstance(resultado_extraccion, dict):
                monto = resultado_extraccion['tasa_bcv']
                get_update_moneda(monto, moneda_nombre)
                await update.message.reply_text(
                    f"{ICONOS_MONEDAS[moneda_nombre]} {moneda_nombre.capitalize()} actualizado en BD: {monto}"
                )
            else:
                await update.message.reply_text(f"⚠️ Error con {moneda_nombre}: {resultado_extraccion}")
        except Exception as e:
            await update.message.reply_text(f"⚠️ Error inesperado con {moneda_nombre}: {e}")

    
    await update.message.reply_text("✅ Actualización completada.")
if __name__ == "__main__":
    main()
