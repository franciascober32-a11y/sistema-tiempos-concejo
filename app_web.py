# SE VERIFICÓ TODO EL CODIGO Y CORRIGIERON LOS ERRORES?

import streamlit as st
import time, json, os, base64

# 1. CONFIGURACIÓN DEL SISTEMA
st.set_page_config(page_title="Sistema de Tiempos - CONCEJAL", layout="wide")

TIEMPOS_MAX = {"INTERVENCIÓN": 600, "RÉPLICA": 300, "PRÓRROGA": 180}
DB_USUARIOS = "usuarios_db.json"
DB_PEDIDOS = "pedidos_turnos.json"
DB_SALDOS = "saldos_consumidos.json"
DB_ESTADO = "estado_timer.json"
IMAGEN_NOMBRE = "fondo.png"

# --- PERSISTENCIA SEGURA ---
def guardar_json(archivo, datos):
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4)

def cargar_json_seguro(archivo, default_tipo):
    if not os.path.exists(archivo): return {} if default_tipo == "dict" else []
    try:
        with open(archivo, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if data is not None else ({} if default_tipo == "dict" else [])
    except: return {} if default_tipo == "dict" else []

# FUNCIONES DE APOYO
def fmt_tiempo(segundos):
    try:
        seg = int(segundos) if segundos is not None else 0
    except (TypeError, ValueError):
        seg = 0
    m, s = divmod(seg, 60)
    return f"{m:02d}:{s:02d}"

def get_base64_img(file):
    if os.path.exists(file):
        with open(file, "rb") as f: return base64.b64encode(f.read()).decode()
    return None

img_data = get_base64_img(IMAGEN_NOMBRE)

# Alarma visual y sonora
def emitir_alarma():
    st.markdown("""
        <audio id="alarma-audio" autoplay loop>
            <source src="https://assets.mixkit.co/sfx/preview/mixkit-warning-buzzer-991.mp3" type="audio/mpeg">
        </audio>
        <script>
            setTimeout(function() {
               var audio = document.getElementById("alarma-audio");
               if(audio) { 
                   audio.volume = 0.8;
                   audio.play().catch(function(error) {
                       console.log("Error al reproducir audio:", error);
                   });
               }
            }, 100);
        </script>
        <div style='
            animation: flash 0.5s linear infinite;
            text-align:center;
            font-size:45px;
            font-weight:bold;
            color:#b30000;
            margin:20px 0;
            padding:15px;
            border:3px solid #b30000;
            border-radius:10px;
            background-color:#ffebee;'>⚠️ ¡TIEMPO FINALIZADO! ⚠️</div>
        <style>
        @keyframes flash {
          0% {background: #ffebee; color: #b30000; border-color: #b30000;}
          50% {background: #b30000; color: #fff; border-color: #fff;}
          100% {background: #ffebee; color: #b30000; border-color: #b30000;}
        }
        </style>
    """, unsafe_allow_html=True)

# ESTILOS CSS Y LOGO CON EFECTO PROFESIONAL
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@700&display=swap');
    .stApp {{ background-color: #FFFFFF; color: #0F172A; }}
    section[data-testid="stSidebar"] {{ background-color: rgba(0, 56, 118, 0.7) !important; border-right: 3px solid #B59410; backdrop-filter: blur(10px); }}
    .sidebar-header {{
        display: flex; flex-direction: column; align-items: center; gap: 15px; padding: 25px 10px; 
        background: rgba(0, 15, 40, 0.5); border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px; margin-bottom: 25px; backdrop-filter: blur(8px);
    }}
    .sidebar-logo {{
        width: 280px; height: auto; object-fit: contain;
        box-shadow: 0 10px 30px rgba(14,23,85, 0.12);
        animation: logo-float 3s ease-in-out infinite;
    }}
    @keyframes logo-float {{
        0% {{ transform:translateY(0px) scale(1); }}
        50% {{ transform:translateY(-10px) scale(1.025); box-shadow:0 16px 27px rgba(50,0,220,.16); }}
        100% {{ transform:translateY(0px) scale(1); }}
    }}
    .sidebar-user {{ color: white; font-weight: bold; text-transform: uppercase; font-size: 35px; text-align: center; }}
    button[data-baseweb="tab"] {{
        font-weight: bold !important; font-size: 18px !important;
        color: #003876 !important; padding: 15px 45px !important; 
        border-radius: 12px 12px 0 0 !important; margin-right: 8px !important;
        background-color: #f8fafc !important; border: 1px solid #e2e8f0 !important;
    }}
    button[aria-selected="true"] {{
        background-color: #001A35 !important; color: white !important;
        border-bottom: 4px solid #B59410 !important;
    }}
    div[data-testid="stHorizontalBlock"] button {{ border-radius: 8px !important; height: 50px; font-weight: bold !important; }}
    @keyframes titileo {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0.4; }} 100% {{ opacity: 1; }} }}
    .boton-activo button {{ animation: titileo 1s infinite ease-in-out !important; border: 2px solid white !important; }}
    .reloj-frame {{ background: #000000; border: 6px solid #444; border-radius: 15px; padding: 30px 10px; text-align: center; max-width: 500px; margin: 10px auto; }}
    .reloj-numeros {{ font-family: 'Orbitron', sans-serif; font-size: 110px !important; color: #00FF00 !important; }}
    .reloj-numeros-alarma {{ font-family: 'Orbitron', sans-serif; font-size: 110px !important; color: #FF0000 !important; animation: flash-numero 0.5s linear infinite !important; }}
    @keyframes flash-numero {{
      0% {{ color: #FF0000; text-shadow: 0 0 10px #FF0000; }}
      50% {{ color: #FF6666; text-shadow: 0 0 20px #FF0000, 0 0 30px #FF0000; }}
      100% {{ color: #FF0000; text-shadow: 0 0 10px #FF0000; }}
    }}

    .animated-logo {{
        display:block;
        margin:0 auto 25px auto;
        width:325px; max-width:85vw; height:auto;
        filter:drop-shadow(0 10px 18px rgba(0,0,0,0.21));
        animation: logo-float 3.5s ease-in-out infinite;
    }}

    .btn-rojo-finalizado button {{
        background-color: #B30000 !important !important;
        color: #FFF !important;
        font-weight: bold !important;
        animation: flash 1s infinite !important;
        border: 2px solid #B30000 !important;
    }}
    
    /* Marca de agua como fondo de toda la información y opciones del usuario invitado */
    .concejal-watermark {{
        position: relative;
        min-height: calc(100vh - 6rem);
        width: 100%;
        padding: 20px;
    }}
    .concejal-watermark::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        width: 100%;
        height: 100%;
        min-height: calc(100vh - 6rem);
        background-image: url('data:image/png;base64,{img_data if img_data else ""}');
        background-repeat: no-repeat;
        background-position: center 50%;
        background-size: cover;
        opacity: 0.15;
        z-index: 0;
        pointer-events: none;
    }}
    /* Asegurar que toda la información y opciones estén por encima de la marca de agua */
    .concejal-watermark > * {{
        position: relative;
        z-index: 10;
    }}
    /* Nombre del concejal */
    .concejal-watermark h1 {{
        position: relative;
        z-index: 10;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
        margin-bottom: 30px;
    }}
    /* Cronómetro */
    .concejal-watermark .reloj-frame {{
        position: relative;
        z-index: 10;
        background-color: rgba(0, 0, 0, 0.9) !important;
    }}
    /* Modalidad (radio buttons) */
    .concejal-watermark .stRadio,
    .concejal-watermark [data-testid="stRadio"] {{
        position: relative;
        z-index: 10;
    }}
    /* Botones (SOLICITAR TURNO, etc.) */
    .concejal-watermark .stButton,
    .concejal-watermark button {{
        position: relative;
        z-index: 10;
    }}
    /* Mensajes informativos */
    .concejal-watermark .stInfo,
    .concejal-watermark .stSuccess,
    .concejal-watermark .stError {{
        position: relative;
        z-index: 10;
    }}
    /* Todos los elementos de Streamlit */
    .concejal-watermark [class*="st"],
    .concejal-watermark [data-testid] {{
        position: relative;
        z-index: 10;
    }}
    </style>
""", unsafe_allow_html=True)

if "user" not in st.session_state: st.session_state.user = None

# --- SIDEBAR ---
if st.session_state.user:
    with st.sidebar:
        logo_html = f"data:image/png;base64,{img_data}" if img_data else ""
        st.markdown(f'<div class="sidebar-header"><img src="{logo_html}" class="sidebar-logo"><div class="sidebar-user">{st.session_state.user}</div></div>', unsafe_allow_html=True)
        if st.button("CERRAR SESIÓN", use_container_width=True): 
            st.session_state.user = None
            st.cache_data.clear()
            st.rerun()

# --- VISTA ADMINISTRADOR ---
if st.session_state.user == "ADMIN":
    estado = cargar_json_seguro(DB_ESTADO, "dict")
    t1, t2, t3 = st.tabs(["CONTROL", "RESUMEN DE TIEMPOS", "SISTEMA"])

    with t1:
        col_list, col_timer = st.columns([1, 2])
        with col_list:
            st.subheader("📌 TURNOS")
            pedidos = cargar_json_seguro(DB_PEDIDOS, "list")
            for i, ped in enumerate(pedidos):
                if st.button(f"HABILITAR {ped['nombre']}", key=f"h_{i}", use_container_width=True):
                    guardar_json(DB_ESTADO, {"activo": True, "nombre": ped['nombre'].upper(), "tipo": ped['tipo'].upper(), "tiempo_restante": TIEMPOS_MAX.get(ped['tipo'], 0), "corriendo": False, "finalizado": False})
                    pedidos.pop(i); guardar_json(DB_PEDIDOS, pedidos); st.rerun()
        with col_timer:
            # Inicializar estado de finalización temporal
            if "finalizando_turno" not in st.session_state:
                st.session_state.finalizando_turno = None
            if "finalizar_timestamp" not in st.session_state:
                st.session_state.finalizar_timestamp = None
            
            # Verificar si hay un turno siendo finalizado (mostrar por 5 segundos)
            if st.session_state.finalizando_turno and st.session_state.finalizar_timestamp:
                tiempo_transcurrido = time.time() - st.session_state.finalizar_timestamp
                if tiempo_transcurrido < 5:
                    # Mostrar información del turno finalizado (sin parpadeo)
                    info_final = st.session_state.finalizando_turno
                    tiempo_restante = int(info_final.get('tiempo_restante', 0))
                    clase_reloj = "reloj-numeros-alarma" if tiempo_restante <= 0 else "reloj-numeros"
                    st.markdown(f"<div class='reloj-frame'><div class='{clase_reloj}'>{fmt_tiempo(tiempo_restante)}</div><div style='color:white; font-size:25px;'>{info_final.get('nombre')} - {info_final.get('tipo')}</div></div>", unsafe_allow_html=True)
                    st.success(f"✅ Turno de {info_final.get('nombre')} - {info_final.get('tipo')} finalizado. Tiempo usado: {info_final.get('tiempo_usado', '00:00')}. Ver resultados en la pestaña 'RESUMEN DE TIEMPOS'.")
                    c1, c2, c3 = st.columns(3)
                    c1.button("▶ INICIAR", disabled=True)
                    c2.button("⏸ PAUSAR", disabled=True)
                    c3.button("⏹ FINALIZAR", disabled=True)
                    # El rerun se manejará en el bucle de control principal
                else:
                    # La limpieza se maneja en el bucle de control principal
                    # La zona quedará limpia automáticamente mostrando "Habilite un turno"
                    pass
            elif estado.get("activo") and not estado.get("finalizado", False):
                tiempo_restante = int(estado.get('tiempo_restante', 0))
                clase_reloj = "reloj-numeros-alarma" if tiempo_restante <= 0 else "reloj-numeros"
                if tiempo_restante <= 0 and estado.get("corriendo") is True:
                    emitir_alarma()
                st.markdown(f"<div class='reloj-frame'><div class='{clase_reloj}'>{fmt_tiempo(tiempo_restante)}</div><div style='color:white; font-size:25px;'>{estado.get('nombre')} - {estado.get('tipo')}</div></div>", unsafe_allow_html=True)
                c1, c2, c3 = st.columns(3)
                if c1.button("▶ INICIAR"): 
                    estado['corriendo'] = True
                    estado['finalizado'] = False
                    guardar_json(DB_ESTADO, estado); st.rerun()
                if c2.button("⏸ PAUSAR"): 
                    estado['corriendo'] = False
                    estado['finalizado'] = False
                    guardar_json(DB_ESTADO, estado)
                    time.sleep(0.2)
                    st.rerun()
                if c3.button("⏹ FINALIZAR"):
                    try:
                        saldos = cargar_json_seguro(DB_SALDOS, "dict")
                        nom = estado.get('nombre', '')
                        tipo_turno = estado.get('tipo', '')
                        tiempo_restante_actual = max(0, int(estado.get('tiempo_restante', 0)))
                        tiempo_maximo = TIEMPOS_MAX.get(tipo_turno, 0)
                        tiempo_usado = max(0, tiempo_maximo - tiempo_restante_actual)
                        
                        if nom and tipo_turno:
                            if nom not in saldos: 
                                saldos[nom] = {"INTERVENCIÓN": 0, "RÉPLICA": 0, "PRÓRROGA": 0}
                            
                            # Acumular el tiempo usado
                            saldos[nom][tipo_turno] = saldos[nom].get(tipo_turno, 0) + tiempo_usado
                            guardar_json(DB_SALDOS, saldos)
                            
                            # Guardar información temporal para mostrar por 5 segundos
                            st.session_state.finalizando_turno = {
                                'nombre': nom,
                                'tipo': tipo_turno,
                                'tiempo_restante': tiempo_restante_actual,
                                'tiempo_usado': fmt_tiempo(tiempo_usado)
                            }
                            st.session_state.finalizar_timestamp = time.time()
                            
                            # Resetear estado completamente
                            guardar_json(DB_ESTADO, {"activo": False, "corriendo": False, "tiempo_restante": 0, "finalizado": False})
                            
                            # Limpiar cache y estados
                            st.cache_data.clear()
                            if "alarma_mostrada" in st.session_state:
                                st.session_state.alarma_mostrada = False
                            
                            st.rerun()
                        else:
                            st.error("Error: No se pudo obtener la información del turno.")
                    except Exception as e:
                        st.error(f"Error al finalizar turno: {str(e)}")
            else: 
                st.info("Habilite un turno.")

    with t2:
        st.subheader("📊 RESUMEN ACUMULADO")
        saldos = cargar_json_seguro(DB_SALDOS, "dict")
        for concejal, consumidos in saldos.items():
            with st.expander(f"👤 CONCEJAL: {concejal}", expanded=True):
                c1, c2, c3 = st.columns(3)
                tiempos = {"INTERVENCIÓN": max(0, TIEMPOS_MAX["INTERVENCIÓN"] - consumidos.get("INTERVENCIÓN", 0)),
                           "RÉPLICA": max(0, TIEMPOS_MAX["RÉPLICA"] - consumidos.get("RÉPLICA", 0)),
                           "PRÓRROGA": max(0, TIEMPOS_MAX["PRÓRROGA"] - consumidos.get("PRÓRROGA", 0))}
                for idx, (tipo, rem) in enumerate(tiempos.items()):
                    col_actual = [c1, c2, c3][idx]
                    es_activo = (estado.get("activo") and estado.get("nombre") == concejal and estado.get("tipo") == tipo)
                    valor_crudo = estado.get('tiempo_restante', 0) if es_activo else rem
                    tiempo_mostrar = int(valor_crudo) if valor_crudo is not None else 0
                    if tiempo_mostrar <= 0:
                        color = "#B30000"
                        clase_animacion = "btn-rojo-finalizado"
                        if es_activo:
                            emitir_alarma()
                    else:
                        color = "#28a745"
                        clase_animacion = "boton-activo" if es_activo and estado.get("corriendo") is True else ""
                    st.markdown(f"<style>div[data-testid='stHorizontalBlock'] div:nth-child({idx+1}) button {{ background-color: {color} !important; color: white !important; }}</style>", unsafe_allow_html=True)
                    with col_actual:
                        st.markdown(f'<div class="{clase_animacion}">', unsafe_allow_html=True)
                        if st.button(f"RETOMAR {tipo[:5]}. ({fmt_tiempo(tiempo_mostrar)})", key=f"btn_{tipo}_{concejal}", disabled=(tiempo_mostrar<=0 or es_activo), use_container_width=True):
                            guardar_json(DB_ESTADO, {"activo": True, "nombre": concejal, "tipo": tipo, "tiempo_restante": tiempo_mostrar, "corriendo": False, "finalizado": False}); st.rerun()
                        st.markdown('</div>', unsafe_allow_html=True)

    with t3:
        st.subheader("⚙️ GESTIÓN DE USUARIOS")
        with st.form("crear_concejal"):
            nuevo_n = st.text_input("NOMBRE DEL CONCEJAL").upper()
            nueva_c = st.text_input("CLAVE")
            if st.form_submit_button("REGISTRAR"):
                u_db = cargar_json_seguro(DB_USUARIOS, "list")
                u_db.append({"nombre": nuevo_n, "clave": nueva_c})
                guardar_json(DB_USUARIOS, u_db); st.success("REGISTRADO")
        st.markdown("---")
        st.markdown("### 🔄 RESET DEL SISTEMA")
        st.warning("⚠️ Esta acción eliminará TODOS los datos: resumen de tiempos, solicitudes pendientes y estado del cronómetro.")
        if st.button("🔄 RESET TOTAL DEL SISTEMA", use_container_width=True, type="primary"):
            # Limpiar resumen de tiempos (saldos consumidos)
            guardar_json(DB_SALDOS, {})
            
            # Limpiar todas las solicitudes/pedidos pendientes
            guardar_json(DB_PEDIDOS, [])
            
            # Resetear estado del cronómetro
            guardar_json(DB_ESTADO, {"activo": False, "corriendo": False, "tiempo_restante": 0, "finalizado": False})
            
            # Limpiar cache y estados de sesión
            st.cache_data.clear()
            if "alarma_mostrada" in st.session_state:
                st.session_state.alarma_mostrada = False
            
            st.success("✅ **RESET COMPLETADO:** Se han eliminado todas las órdenes, solicitudes y resumen de tiempos.")
            time.sleep(2)
            st.rerun()

    # --- BUCLE DE CONTROL (AJUSTADO PARA NO REINICIAR SI SE PAUSA) ---
    # Si hay un turno siendo finalizado, manejar el temporizador de 5 segundos
    if st.session_state.finalizando_turno and st.session_state.finalizar_timestamp:
        tiempo_transcurrido = time.time() - st.session_state.finalizar_timestamp
        if tiempo_transcurrido >= 5:
            # Limpiar después de 5 segundos - reset automático (solo una vez)
            if st.session_state.finalizando_turno is not None:
                st.session_state.finalizando_turno = None
                st.session_state.finalizar_timestamp = None
                guardar_json(DB_ESTADO, {"activo": False, "corriendo": False, "tiempo_restante": 0, "finalizado": False})
                st.cache_data.clear()
                st.rerun()
        else:
            # Hacer rerun solo cada segundo para actualizar sin parpadeo excesivo
            time.sleep(1)
            st.rerun()
    elif estado.get("activo") and estado.get("corriendo") is True and not estado.get("finalizado", False):
        tiempo = int(estado.get("tiempo_restante", 0))
        if tiempo > 0:
            time.sleep(1)
            check = cargar_json_seguro(DB_ESTADO, "dict")
            if check.get("corriendo") is True and not check.get("finalizado", False):
                nuevo_tiempo = max(0, check.get('tiempo_restante', 0) - 1)
                check['tiempo_restante'] = nuevo_tiempo
                guardar_json(DB_ESTADO, check)
                # Si llegó a 0, activar alarma antes de continuar
                if nuevo_tiempo == 0:
                    # La alarma se mostrará en el siguiente rerun
                    pass
            st.rerun()
        else:
            # Tiempo llegó a 0 - mostrar alarma y mantener estado por unos segundos
            if "alarma_mostrada" not in st.session_state or not st.session_state.alarma_mostrada:
                emitir_alarma()
                st.session_state.alarma_mostrada = True
                time.sleep(3)  # Mantener alarma visible por 3 segundos
            else:
                # Después de mostrar la alarma, resetear estado
                st.session_state.alarma_mostrada = False
                guardar_json(DB_ESTADO, {"activo": False, "corriendo": False, "tiempo_restante": 0, "finalizado": True})
                st.cache_data.clear()
            st.rerun()
    else:
        # Resetear flag de alarma si no hay timer activo
        if "alarma_mostrada" in st.session_state:
            st.session_state.alarma_mostrada = False
        time.sleep(2.0)
        st.rerun() 

elif st.session_state.user:
    estado = cargar_json_seguro(DB_ESTADO, "dict")
    st.markdown('<div class="concejal-watermark">', unsafe_allow_html=True)
    st.markdown(f"<h1 style='text-align:center;'>CONCEJAL: {st.session_state.user}</h1>", unsafe_allow_html=True)
    if estado.get("activo") and estado.get("nombre") == st.session_state.user and not estado.get("finalizado", False):
        tiempo_restante = int(estado.get('tiempo_restante', 0))
        clase_reloj = "reloj-numeros-alarma" if tiempo_restante <= 0 else "reloj-numeros"
        if tiempo_restante <= 0 and estado.get("corriendo") is True:
            emitir_alarma()
            st.markdown(f"<div class='reloj-frame'><div class='{clase_reloj}'>00:00</div></div>", unsafe_allow_html=True)
            st.markdown("<div class='btn-rojo-finalizado'><button disabled style='width:100%'>TIEMPO FINALIZADO</button></div>", unsafe_allow_html=True)
            time.sleep(2)
        else:
            st.markdown(f"<div class='reloj-frame'><div class='{clase_reloj}'>{fmt_tiempo(tiempo_restante)}</div></div>", unsafe_allow_html=True)
        time.sleep(1); st.rerun()
    elif estado.get("finalizado", False) and estado.get("nombre") == st.session_state.user:
        st.info("✅ Tu turno ha sido finalizado. Los resultados están disponibles en la pestaña 'RESUMEN DE TIEMPOS' del administrador.")
        time.sleep(3); st.rerun()
    else:
        tipo = st.radio("MODALIDAD:", ["INTERVENCIÓN", "RÉPLICA", "PRÓRROGA"])
        if st.button("🔴 SOLICITAR TURNO"):
            p = cargar_json_seguro(DB_PEDIDOS, "list"); p.append({"nombre": st.session_state.user, "tipo": tipo}); guardar_json(DB_PEDIDOS, p); st.success("ENVIADO")
        time.sleep(3); st.rerun()
    st.markdown('</div>', unsafe_allow_html=True) 
else:
    _, col_login, _ = st.columns([1, 1, 1])
    with col_login:
        if img_data:
            st.markdown(f"<img src='data:image/png;base64,{img_data}' class='animated-logo'>", unsafe_allow_html=True)
        u = st.text_input("USUARIO").upper(); p = st.text_input("CLAVE", type="password")
        if st.button("INGRESAR", use_container_width=True):
            if u == "ADMIN" and p == "Sopo2026*": st.session_state.user = "ADMIN"; st.rerun()
            else:
                users = cargar_json_seguro(DB_USUARIOS, "list")
                if any(x['nombre'].upper() == u and x['clave'] == p for x in users): st.session_state.user = u; st.rerun()
                else: st.error("DATOS INCORRECTOS")